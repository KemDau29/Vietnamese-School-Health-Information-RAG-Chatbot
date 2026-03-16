import json
import re
import unicodedata
import os

class MedicalDataCleaner:
    def __init__(self):
        # 1. Blacklist cứng (Thông tin rác, hành chính)
        self.hard_blacklist = [
            "địa chỉ:", "trụ sở:", "hotline:", "điện thoại:", "email:", 
            "tổng đài:", "fax:", "mã số thuế:", "số gpxd:", "tòa soạn",
            "giấy phép số", "chịu trách nhiệm nội dung", "bản quyền thuộc",
            "chấm điểm bệnh viện", "bảng giá dịch vụ", "thủ tục bảo hiểm",
            "khám chữa bệnh bhyt", "hướng dẫn thủ tục", "sơ đồ tổ chức",
            "lịch làm việc", "phòng số:", "tầng:"
        ]
        
        # 2. Blacklist điều hướng (Menu, Social)
        self.nav_blacklist = [
            "trang chủ", "về chúng tôi", "chính sách bảo mật", "điều khoản sử dụng",
            "sơ đồ trang web", "kết nối với chúng tôi", "ghi rõ nguồn", 
            "xem thêm", "đọc thêm", "bài viết liên quan", "tin liên quan",
            "facebook", "twitter", "instagram", "youtube", "linkedin"
        ]

        # 3. Whitelist Keywords (Dựa trên bộ query của bạn)
        # Các từ khóa này dùng để kiểm tra xem bài viết có thuộc chủ đề y tế trường học không
        self.medical_keywords = [
            "y tế", "sức khỏe", "học sinh", "trường học", "học đường", "lớp học",
            "sơ cứu", "cấp cứu", "bệnh", "truyền nhiễm", "triệu chứng", "điều trị",
            "phòng tránh", "dịch bệnh", "vắc xin", "tiêm chủng", "sốt xuất huyết",
            "tay chân miệng", "đau mắt đỏ", "thủy đậu", "sởi", "quai bị", "rubella",
            "cúm", "hô hấp", "giun sán", "coronavirus", "covid", "tai nạn", "thương tích",
            "ngất xỉu", "đột quỵ", "vết thương", "cầm máu", "gãy xương", "bong gân",
            "chảy máu cam", "hóc dị vật", "ngạt thở", "heimlich", "điện giật", "bỏng",
            "động kinh", "co giật", "côn trùng cắn", "stress", "trầm cảm", "lo âu",
            "tâm lý", "bạo lực", "dinh dưỡng", "an toàn thực phẩm", "ngộ độc",
            "béo phì", "thừa cân", "giấc ngủ", "thực đơn", "vệ sinh", "khử khuẩn",
            "rửa tay", "nước sạch", "rác thải y tế"
        ]

    def is_relevant(self, title):
        """Kiểm tra tiêu đề có chứa từ khóa y tế trường học hay không"""
        if not title: return False
        title_lower = title.lower()
        # Tính điểm liên quan: Phải có ít nhất 1 từ khóa y tế/bệnh + 1 từ khóa đối tượng/ngữ cảnh
        # Hoặc chứa các từ khóa ghép cụ thể (sơ cứu, sốt xuất huyết...)
        has_medical = any(kw in title_lower for kw in self.medical_keywords)
        return has_medical

    def clean(self, text):
        if not text: return ""

        # Chuẩn hóa Unicode
        text = unicodedata.normalize('NFC', text)
        text = text.replace('\xa0', ' ').replace('&nbsp;', ' ')
        
        # Cắt bỏ phần "Tài liệu tham khảo" và "Xem thêm"
        ref_keywords = [r"\nTài liệu tham khảo", r"\nChú thích", r"\nReferences", r"\nLiên kết ngoài", r"\nXem thêm"]
        for kw in ref_keywords:
            match = re.search(kw, text, flags=re.IGNORECASE)
            if match:
                text = text[:match.start()]
                break

        # Xóa trích dẫn Wikipedia và các ký tự thừa
        text = re.sub(r'\[\d+\]', '', text)
        text = re.sub(r'\[sửa(?: |\|)mã nguồn\]', '', text)
        text = re.sub(r'\[sửa\]', '', text)

        # Xóa câu quảng cáo chèn giữa bài
        text = re.sub(r'(?i)^(xem thêm|đọc thêm|bài viết liên quan|tin liên quan|click để xem|tải ứng dụng|đặt lịch khám):.*', '', text, flags=re.MULTILINE)

        lines = text.split('\n')
        processed_lines = []
        seen_lines = set()

        for line in lines:
            line_strip = line.strip()
            line_lower = line_strip.lower()

            # Lọc dòng rác (Ngắn, trùng, blacklist)
            if len(line_strip) < 30: continue
            if line_lower in seen_lines: continue
            if any(word in line_lower for word in self.hard_blacklist): continue
            if len(line_strip) < 80 and any(word in line_lower for word in self.nav_blacklist): continue
            if re.match(r'^[| \-_+=*#@]+$', line_strip): continue

            processed_lines.append(line_strip)
            seen_lines.add(line_lower)

        return "\n\n".join(processed_lines)

def run_cleaning(input_path, output_path):
    cleaner = MedicalDataCleaner()
    if not os.path.exists(input_path):
        print("❌ Không tìm thấy file đầu vào!")
        return

    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    cleaned_data = []
    skipped_irrelevant = 0

    for item in data:
        title = item.get('title', '')
        
        # BƯỚC 1: LỌC THEO TIÊU ĐỀ (Relevancy Filter)
        if not cleaner.is_relevant(title):
            skipped_irrelevant += 1
            continue

        # BƯỚC 2: LÀM SẠCH NỘI DUNG
        raw_text = item.get('content') or item.get('raw_content', '')
        if raw_text:
            cleaned_text = cleaner.clean(raw_text)
            
            # BƯỚC 3: KIỂM TRA ĐỘ DÀI SAU LÀM SẠCH
            if len(cleaned_text) > 400: # Giảm xuống 400 để lấy được các bài sơ cứu ngắn nhưng chất lượng
                item['content'] = cleaned_text
                if 'raw_content' in item: del item['raw_content']
                cleaned_data.append(item)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(cleaned_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Hoàn tất!")
    print(f"- Giữ lại: {len(cleaned_data)} bài viết.")
    print(f"- Loại bỏ {skipped_irrelevant} bài không liên quan đến y tế học đường.")

if __name__ == "__main__":
    run_cleaning("health_school_raw_data.json", "health_school_cleaned.json")