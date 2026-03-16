import json
import re
import os

class MedicalChunker:
    def __init__(self, chunk_size=1000, chunk_overlap=200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def is_meaningful_chunk(self, text):
        """Lọc bỏ các chunk rác chứa toàn mã số khoa học hoặc danh sách tác giả"""
        # Nếu chứa quá nhiều mã số PMID, DOI, ISSN... -> Rác
        scientific_codes = len(re.findall(r'(PMID|DOI|ISSN|PMC|doi:|issn:)', text, re.IGNORECASE))
        if scientific_codes > 2: return False
        
        # Kiểm tra tỷ lệ chữ cái (Tránh đoạn chứa toàn số/ký tự đặc biệt)
        letters = len(re.findall(r'[a-zA-ZÀ-ỹ]', text))
        if letters < len(text) * 0.4: return False # Chữ cái phải chiếm > 40%
        
        return True

    def split_text(self, text):
        chunks = []
        start = 0
        text_len = len(text)

        while start < text_len:
            end = start + self.chunk_size
            if end >= text_len:
                chunk_content = text[start:].strip()
                if self.is_meaningful_chunk(chunk_content):
                    chunks.append(chunk_content)
                break
            
            # Tìm điểm ngắt tại dấu chấm câu hoặc xuống dòng
            chunk_end = end
            search_range = text[max(start, end - 120):end]
            match = re.search(r'[.\n?!](?=[ \n]|$)', search_range[::-1])
            
            if match:
                chunk_end = end - match.start()
            else:
                # Nếu không có dấu chấm, tìm dấu cách để không cắt đôi từ
                space_match = re.search(r'\s', search_range[::-1])
                if space_match:
                    chunk_end = end - space_match.start()

            chunk_content = text[start:chunk_end].strip()
            
            # Chỉ thêm vào nếu chunk mang ý nghĩa
            if self.is_meaningful_chunk(chunk_content):
                chunks.append(chunk_content)
            
            # Tính điểm bắt đầu mới (Overlap)
            start = chunk_end - self.chunk_overlap
            # Đảm bảo start bắt đầu ở đầu một từ
            while start < chunk_end and text[start] not in [' ', '\n']:
                start += 1
            start += 1

        return chunks

def run_chunking(input_path, output_path):
    chunker = MedicalChunker()
    if not os.path.exists(input_path): return

    with open(input_path, 'r', encoding='utf-8') as f:
        articles = json.load(f)

    final_chunks = []
    for article in articles:
        content = article.get('content', '')
        chunks = chunker.split_text(content)
        
        for i, chunk_text in enumerate(chunks):
            final_chunks.append({
                "id": f"{article['url']}_{i}",
                "text": chunk_text,
                "metadata": {
                    "title": article.get('title'),
                    "url": article.get('url'),
                    "chunk_index": i
                }
            })

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(final_chunks, f, ensure_ascii=False, indent=2)
    print(f"✅ Đã tạo: {len(final_chunks)} chunks.")

if __name__ == "__main__":
    run_chunking("health_school_cleaned.json", "health_school_chunks_final.json")