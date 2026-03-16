import json
import os
import torch
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
#LƯU Ý: FILE NÀY CHẠY TRÊN GOOGLE COLAB SẼ DỄ DÀNG HƠN
# 1. Cấu hình thiết bị để chạy mô hình
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"🚀 Đang sử dụng thiết bị: {device}")

def run_embedding(input_file, model_name="BAAI/bge-m3", output_dir="faiss_index"):
    # 2. Đọc file chunks đã làm sạch
    if not os.path.exists(input_file):
        print(f"❌ Không tìm thấy file: {input_file}")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        chunks_data = json.load(f)
    
    # Chỉ lấy phần text để tạo vector
    texts = [item['text'] for item in chunks_data]
    print(f"📄 Đã nạp {len(texts)} đoạn văn.")

    # 3. Tải mô hình Embedding (BAAI/bge-m3)
    print(f"📥 Đang tải mô hình {model_name}...")
    model = SentenceTransformer(model_name, device=device)

    # 4. Tiến hành Embedding
    print(f"🧠 Đang chuyển đổi văn bản thành Vector (Embedding)...")
    embeddings = model.encode(texts, show_progress_bar=True, batch_size=32)
    
    # Chuyển đổi sang định dạng float32 (bắt buộc cho FAISS)
    embeddings = np.array(embeddings).astype('float32')

    # 5. Tạo và cấu hình FAISS Index
    dimension = embeddings.shape[1] # bge-m3 có 1024 chiều
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)

    # 6. Lưu trữ kết quả
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Lưu file index (chứa các con số vector)
    faiss.write_index(index, os.path.join(output_dir, "index.faiss"))
    
    # Lưu file metadata (chứa text gốc và url để đối soát)
    with open(os.path.join(output_dir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(chunks_data, f, ensure_ascii=False, indent=2)

    print(f"✅ THÀNH CÔNG! Thư mục '{output_dir}' đã sẵn sàng để sử dụng.")

# Chạy hàm
run_embedding("health_school_chunks_final.json")