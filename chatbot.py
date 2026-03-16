import os
import json
import logging
import requests
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# Cấu hình log theo tiêu chuẩn hệ thống
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class MedicalAssistant:
    def __init__(self):
        self.index_file = "index.faiss"
        self.meta_file = "metadata.json"
        self.ollama_api = "http://localhost:11434/api/generate"
        self._bootstrap_system()

    def _bootstrap_system(self):
        """Kiểm tra file và nạp mô hình khi khởi động"""
        if not all(os.path.exists(f) for f in [self.index_file, self.meta_file]):
            logger.error("Thiếu file index.faiss hoặc metadata.json ở thư mục gốc!")
            raise SystemExit(1)

        try:
            logger.info("Đang tải dữ liệu tri thức (BGE-M3)...")
            self.encoder = SentenceTransformer('BAAI/bge-m3')
            self.vector_db = faiss.read_index(self.index_file)
            
            with open(self.meta_file, "r", encoding="utf-8") as f:
                self.metadata = json.load(f)
            logger.info(f"Hệ thống sẵn sàng với {len(self.metadata)} tài liệu.")
        except Exception as e:
            logger.critical(f"Không thể khởi động hệ thống: {e}")
            raise

    def find_knowledge(self, query, limit=3, threshold=1.05): 
        query_vector = self.encoder.encode([query]).astype('float32')
        faiss.normalize_L2(query_vector)
        
        distances, indices = self.vector_db.search(query_vector, limit)

        context_pieces = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx != -1 and dist <= threshold: 
                item = self.metadata[idx]
                context_pieces.append({
                    "text": item['text'],
                    "source": item['metadata'].get('title', 'Tài liệu y tế'),
                    "score": float(dist) 
                })
            elif idx != -1:
                logger.info(f"Bỏ qua đoạn văn có L2 cao: {dist:.4f}")
                    
        return context_pieces

    def get_ai_response(self, query, context_docs):
        if not context_docs:
            return "Xin lỗi, tôi không tìm thấy thông tin này trong tài liệu y tế học đường."

        # Debug console
        print("\n" + "-"*30)
        context_text = ""
        for i, d in enumerate(context_docs):
            print(f"📍 Nguồn {i+1} (L2:{d['score']:.3f}): {d['source']}")
            context_text += f"TÀI LIỆU {i+1}: {d['text']}\n\n"

        # Prompt
        full_prompt = (
            f"<start_of_turn>user\n"
            f"Bạn là trợ lý y tế học đường. Hãy dùng TÀI LIỆU sau để trả lời CÂU HỎI.\n"
            f"Trả lời ngắn gọn, các bước sơ cứu trình bày dạng gạch đầu dòng.\n\n"
            f"TÀI LIỆU:\n{context_text}\n"
            f"CÂU HỎI: {query}<start_of_turn>\n"
            f"<start_of_turn>model\n"
        )

        try:
            payload = {
                "model": "gemma3:1b",
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,  
                    "top_p": 0.9,
                    "num_predict": 512   
                }
            }
            
            req = requests.post(self.ollama_api, json=payload, timeout=60)
            req.raise_for_status()
            result = req.json()
            answer = result.get('response', "").strip()

            if len(answer) < 10 or "không hỗ trợ" in answer.lower():
                 return "Dữ liệu hiện có không đủ thông tin chi tiết. Vui lòng liên hệ phòng y tế."

            # Gom nhóm và làm sạch tên nguồn
            unique_sources = list({d['source'] for d in context_docs if d['source']})
            source_str = ", ".join(unique_sources)
            
            return f"{answer}\n\n(Nguồn: {source_str})"
            
        except requests.exceptions.ConnectionError:
            return "⚠️ Lỗi: Không thể kết nối với Ollama. Hãy đảm bảo Ollama đang chạy."
        except Exception as e:
            return f"⚠️ Lỗi xử lý: {str(e)}"

# --- Khởi chạy Chatbot ---
if __name__ == "__main__":
    assistant = MedicalAssistant()
    
    print("\n" + "="*40)
    print("   TRỢ LÝ SƠ CỨU Y TẾ HỌC ĐƯỜNG")
    print("="*40)

    while True:
        user_query = input("\n👤 Bạn cần hỏi gì: ").strip()
        if user_query.lower() in ['exit', 'thoát', 'q']:
            print("Tạm biệt!")
            break
        
        if not user_query: continue

        print("🔍 Đang tra cứu...")
        docs = assistant.find_knowledge(user_query)
        
        print("🧠 AI đang phân tích...")
        response = assistant.get_ai_response(user_query, docs)
        
        print(f"\n🤖 {response}")