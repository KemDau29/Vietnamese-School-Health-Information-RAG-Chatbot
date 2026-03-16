import json
import time
import re
import logging
from ddgs import DDGS
import trafilatura

SEARCH_QUERIES = [
"Các bệnh truyền nhiễm phổ biến ở học sinh",
"Triệu chứng và cách điều trị sốt xuất huyết ở học sinh",
"Cách nhận biết bệnh tay chân miệng và biện pháp xử lý tại trường",
"Cách phong ngừa và xử lý bệnh giun sán ở trẻ em học đường",
"Phòng ngừa và xử lý bệnh thủy đậu trong môi trường học đường",
"Dấu hiệu và biện pháp phòng ngừa sốt xuất huyết cho học sinh",
"Dấu hiệu và phòng ngừa coronavirus (COVID-19) trong trường học",
"Phòng chống bệnh đau mắt đỏ lây lan trong lớp học",
"Quy trình cách ly học sinh nghi mắc bệnh truyền nhiễm",
"Lịch tiêm chủng mở rộng cho trẻ em độ tuổi học đường",
"Các bệnh thường gặp ở học sinh và cách sơ cứu ban đầu",
"Dấu hiệu bệnh sởi, quai bị, rubella và biến chứng",
"Cách phòng ngừa bệnh cúm mùa và các bệnh đường hô hấp trong trường học",
"Quy trình sơ cứu học sinh bị ngất xỉu, đột quỵ",
"Cách xử lý vết thương hở, trầy xước và cầm máu nhanh",
"Sơ cứu gãy xương và bong gân trong giờ thể dục",
"Sơ cứu chảy máu cam mũi ở học sinh",
"Các tai nạn thường gặp trong trường học và cách xử lý",
"Cách xử lý khi học sinh bị hóc dị vật, ngạt thở (nghiệm pháp Heimlich)",
"Sơ cứu điện giật và bỏng nhiệt trong phòng thí nghiệm",
"Xử lý tình huống học sinh bị động kinh, co giật",
"Cách sơ cứu khi bị động vật, côn trùng cắn tại trường",
"Dấu hiệu trầm cảm và lo âu ở lứa tuổi học sinh"
"Cách nhận biết và hỗ trợ học sinh bị stress do áp lực thi cử",
"Kỹ năng giải tỏa tâm lý và quản lý cảm xúc cho học sinh",
"Hậu quả của bạo lực học đường đối với sức khỏe tâm thần",
"Vai trò của phòng tư vấn tâm lý học đường",
"Tiêu chuẩn vệ sinh an toàn thực phẩm tại bếp ăn tập thể trường học",
"Chế độ dinh dưỡng hợp lý cho học sinh theo từng cấp học",
"ngủ đủ giấc và tác động đến sức khỏe học sinh",
"Ảnh hưởng của thiết bị điện tử đến giấc ngủ và sức khỏe học sinh",
"Biện pháp phòng tránh béo phì và thừa cân ở học sinh",
"Cách nhận biết và sơ cứu ngộ độc thực phẩm tập thể",
"Tác hại của đồ ăn nhanh và nước ngọt đối với trẻ em",
"Xây dựng thực đơn trường học đủ chất giúp phát triển trí não",
"Quy trình vệ sinh khử khuẩn lớp học theo hướng dẫn Bộ Y tế",
"Các bước rửa tay đúng cách bằng xà phòng cho học sinh",
"Đảm bảo nguồn nước sạch sinh hoạt trong trường học",
"Cách xử lý rác thải y tế tại phòng y tế học đường",
]

OUTPUT_FILE = "health_school_raw_data.json"
MAX_RESULTS_PER_QUERY = 15
MIN_CONTENT_LENGTH = 500 

# Setup logging 
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

# Từ khóa kiểm tra bối cảnh (Context Filter)

def extract_main_content(url):
    """Sử dụng Trafilatura để lấy nội dung chính, bỏ qua rác"""
    try:
        # Tải trang
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return None

        # Mặc định bỏ header, footer, sidebars
        raw_result = trafilatura.extract(
            downloaded, 
            include_comments=False,
            include_tables=True,
            no_fallback=False
        )
        
        if not raw_result:
            return None

        return re.sub(r" +", " ", raw_result).strip()
        
    except Exception as e:
        logging.error(f"Lỗi extract {url}: {e}")
        return None

def run_crawl_raw():
    final_results = []
    visited_urls = set()
    with DDGS() as ddgs:
        for query in SEARCH_QUERIES:
            logging.info(f"🔍 Searching Raw: {query}")
            results = ddgs.text(query, max_results=MAX_RESULTS_PER_QUERY)
            for r in results:
                url = r.get("href")
                if not url or url in visited_urls: continue
                visited_urls.add(url)
                
                downloaded = trafilatura.fetch_url(url)
                if downloaded:
                    # Lấy thô tối đa từ Trafilatura
                    raw_content = trafilatura.extract(downloaded, include_tables=True)
                    if raw_content:
                        final_results.append({
                            "title": r.get("title"),
                            "url": url,
                            "raw_content": raw_content, # Lưu nội dung chưa xử lý
                            "query": query
                        })
                        logging.info(f" ✅ Fetched Raw: {url}")
                time.sleep(1.5)
    return final_results

if __name__ == "__main__":
    data = run_crawl_raw()
    
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"\n--- HOÀN THÀNH ---")
    print(f"Tổng số bài viết: {len(data)}")
    print(f"Lưu tại: {OUTPUT_FILE}")