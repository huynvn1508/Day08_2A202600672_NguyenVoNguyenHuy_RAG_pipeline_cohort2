# Báo Cáo Kết Quả Bài Làm Cá Nhân — RAG Pipeline v2

Báo cáo này được tổng hợp tự động từ việc phân tích mã nguồn trong thư mục `src/` và chạy bộ kiểm thử tự động `pytest tests/ -v` bằng môi trường Python macOS.

**Kết quả kiểm thử:** Toàn bộ **35/35 tests** đã vượt qua thành công (**PASSED**).

---

## 📊 Bảng Điểm Tổng Hợp

| Task | Nội dung | Điểm Tối Đa | Trạng thái | Điểm Đạt Được |
| :---: | :--- | :---: | :---: | :---: |
| **1** | Thu thập văn bản pháp luật (≥3 files trong `data/landing/legal/`) | 3 | **PASSED** | **3 / 3** |
| **2** | Crawl bài báo (≥5 files trong `data/landing/news/`) | 3 | **PASSED** | **3 / 3** |
| **3** | Convert markdown (các file trong `data/standardized/`) | 4 | **PASSED** | **4 / 4** |
| **4** | Chunking + Indexing (vector store `data/vectorstore.json` có dữ liệu) | 7 | **PASSED** | **7 / 7** |
| **5** | Semantic search trả về kết quả đúng format, được sắp xếp | 6 | **PASSED** | **6 / 6** |
| **6** | Lexical search (BM25) trả về kết quả đúng format | 6 | **PASSED** | **6 / 6** |
| **7** | Reranking hoạt động (Cross-Encoder / MMR / RRF), output re-sorted | 6 | **PASSED** | **6 / 6** |
| **8** | PageIndex query trả về kết quả (Vectorless search) | 4 | **PASSED** | **4 / 4** |
| **9** | Retrieval pipeline + fallback logic hoạt động khi điểm thấp | 7 | **PASSED** | **7 / 7** |
| **10** | Generation có citation + reorder (tránh "lost in the middle") | 4 | **PASSED** | **4 / 4** |
| **TỔNG**| | **50** | **HOÀN THÀNH** | **50 / 50** |

---

## 🔍 Chi Tiết Từng Nhiệm Vụ

### Task 1: Thu thập văn bản pháp luật
* **Thư mục lưu trữ:** `data/landing/legal/`
* **Danh sách tệp tin đã thu thập:**
  1. `luat-phong-chong-ma-tuy-2000.doc` (132.5 KB)
  2. `luat-phong-chong-ma-tuy-2008.pdf` (173.8 KB)
  3. `luat-phong-chong-ma-tuy-2022.pdf` (439.5 KB)
  4. `luat-phong-chong-ma-tuy-2026.pdf` (9.8 MB)
* **Đánh giá:** Đáp ứng đầy đủ số lượng tối thiểu (≥3 tệp tin) và dung lượng (>1KB).

### Task 2: Crawl bài báo
* **Thư mục lưu trữ:** `data/landing/news/`
* **Công cụ sử dụng:** Thư viện `crawl4ai` (với fallback sử dụng `requests` + `BeautifulSoup`).
* **Các URL đã crawl:** 5 bài báo tin tức liên quan tới nghệ sĩ Việt Nam và ma túy (được lưu từ `article_01.json` đến `article_05.json` với đầy đủ metadata: `url`, `title`, `date_crawled`, `content_markdown`).
* **Đánh giá:** Vượt qua kiểm thử metadata và kích thước tệp tin (>500 bytes).

### Task 3: Convert Markdown
* **Thư mục lưu trữ:** `data/standardized/`
* **Công cụ sử dụng:** Microsoft `markitdown`.
* **Cơ chế hoạt động:**
  - Đối với văn bản pháp luật: Chuyển đổi PDF/DOCX sang định dạng Markdown.
  - Đối với tin tức: Đọc các file JSON từ Task 2 và chuyển đổi sang `.md` có đính kèm phần Header (metadata).
* **Đánh giá:** Các file markdown được chuẩn hóa thành công với nội dung phong phú (>200 ký tự).

### Task 4: Chunking & Indexing
* **Mã nguồn:** [task4_chunking_indexing.py](file:///Users/huyvo/Desktop/VinAI/VinAI/Day08_RAG_pipeline_cohort2/src/task4_chunking_indexing.py)
* **Chiến lược phân mảnh (Chunking):**
  - Sử dụng `RecursiveCharacterTextSplitter` với các ký tự phân tách: `["\n\n", "\n", ". ", " ", ""]`.
  - Cấu hình: `CHUNK_SIZE = 500` ký tự (giúp giữ thông tin cô đọng, vừa đủ một ý luật hoặc tin tức), `CHUNK_OVERLAP = 50` ký tự (tránh mất ngữ cảnh ở biên phân mảnh).
* **Embedding Model:** `text-embedding-3-small` của OpenAI với số chiều vector (dimension) là `1536`.
* **Vector Store:** Cơ sở dữ liệu dạng file JSON cục bộ (`data/vectorstore.json` ~15.5 MB), chứa nội dung các mảnh, thông tin metadata cùng vector tương ứng.

### Task 5: Semantic Search (Dense Retrieval)
* **Mã nguồn:** [task5_semantic_search.py](file:///Users/huyvo/Desktop/VinAI/VinAI/Day08_RAG_pipeline_cohort2/src/task5_semantic_search.py)
* **Cơ chế hoạt động:**
  - Tạo vector embedding cho câu truy vấn (query) bằng API OpenAI `text-embedding-3-small`.
  - Tính toán độ tương đồng Cosine (Cosine Similarity) giữa vector truy vấn và toàn bộ cơ sở dữ liệu vector trong `data/vectorstore.json` bằng NumPy.
  - Trả về danh sách được sắp xếp giảm dần theo điểm số similarity.

### Task 6: Lexical Search (BM25)
* **Mã nguồn:** [task6_lexical_search.py](file:///Users/huyvo/Desktop/VinAI/VinAI/Day08_RAG_pipeline_cohort2/src/task6_lexical_search.py)
* **Thư viện sử dụng:** `rank-bm25` (`BM25Okapi`).
* **Cơ chế hoạt động:** Phân tách (tokenize) từ khóa trong corpus và câu truy vấn (query) để tính toán điểm số BM25, trả về các đoạn văn bản có mức độ trùng lặp từ khóa cao nhất (chỉ lấy các kết quả có điểm score > 0).

### Task 7: Reranking
* **Mã nguồn:** [task7_reranking.py](file:///Users/huyvo/Desktop/VinAI/VinAI/Day08_RAG_pipeline_cohort2/src/task7_reranking.py)
* **Các phương pháp hỗ trợ:**
  - **Cross-Encoder:** Gửi yêu cầu qua API `jina-reranker-v2-base-multilingual`. Nếu gặp lỗi mạng hoặc API Key không hợp lệ, sẽ tự động fallback sang mô hình cục bộ `mixedbread-ai/mxbai-rerank-xsmall-v1` hoặc thuật toán sắp xếp điểm cơ bản.
  - **MMR (Maximal Marginal Relevance):** Giúp cân bằng giữa tính liên quan của kết quả và tính đa dạng để tránh trùng lặp thông tin.
  - **RRF (Reciprocal Rank Fusion):** Hợp nhất bảng xếp hạng từ nhiều thuật toán truy xuất khác nhau.

### Task 8: PageIndex Vectorless RAG
* **Mã nguồn:** [task8_pageindex_vectorless.py](file:///Users/huyvo/Desktop/VinAI/VinAI/Day08_RAG_pipeline_cohort2/src/task8_pageindex_vectorless.py)
* **Cơ chế hoạt động:** Tích hợp với nền tảng PageIndex thông qua `PageIndexClient`. Upload tài liệu lên hệ thống và sử dụng structural understanding của PageIndex API để thực hiện truy vấn RAG không cần tự lưu trữ vector.

### Task 9: Retrieval Pipeline
* **Mã nguồn:** [task9_retrieval_pipeline.py](file:///Users/huyvo/Desktop/VinAI/VinAI/Day08_RAG_pipeline_cohort2/src/task9_retrieval_pipeline.py)
* **Cơ chế hoạt động:**
  - Chạy song song cả hai phương thức tìm kiếm Semantic Search (Dense) và Lexical Search (Sparse).
  - Hợp nhất kết quả bằng phương pháp Reciprocal Rank Fusion (RRF).
  - Áp dụng bộ lọc Reranker (mặc định Cross-Encoder) để sắp xếp lại các tài liệu liên quan nhất lên trên.
  - **Fallback Logic:** Nếu điểm số cao nhất của kết quả tìm kiếm nhỏ hơn `SCORE_THRESHOLD = 0.3`, hệ thống sẽ tự động gọi phương thức tìm kiếm PageIndex Vectorless (Task 8) để cứu cánh thông tin.

### Task 10: Generation Có Citation & Reordering
* **Mã nguồn:** [task10_generation.py](file:///Users/huyvo/Desktop/VinAI/VinAI/Day08_RAG_pipeline_cohort2/src/task10_generation.py)
* **Cơ chế hoạt động:**
  - **Đảo thứ tự tài liệu (Reordering):** Sắp xếp các đoạn văn bản theo thứ tự đặc biệt `[1, 3, 5, 4, 2]` (các đoạn quan trọng nhất ở đầu và cuối ngữ cảnh) nhằm tránh hiện tượng mô hình ngôn ngữ lớn bị "quên" thông tin ở giữa (Lost in the Middle).
  - **Prompting:** Định cấu hình hệ thống nhắc nhở (System Prompt) yêu cầu LLM (`gpt-4o-mini`) trả lời hoàn toàn dựa vào ngữ cảnh và đính kèm số trích dẫn trong ngoặc vuông (ví dụ: `[luat-phong-chong-ma-tuy-2022.pdf]`).
  - Nếu không đủ dữ kiện, mô hình sẽ trả về: *"Tôi không thể xác minh thông tin này từ nguồn hiện có"*.

---

## 🧪 Kết Quả Chạy Thử Nghiệm Thực Tế (Test Logs)

```bash
platform darwin -- Python 3.13.13, pytest-9.0.3, pluggy-1.6.0
collected 35 items

tests/test_individual.py::TestTask1::test_files_not_empty PASSED         [  2%]
tests/test_individual.py::TestTask1::test_landing_legal_dir_exists PASSED [  5%]
tests/test_individual.py::TestTask1::test_minimum_3_legal_files PASSED   [  8%]
tests/test_individual.py::TestTask2::test_json_files_have_metadata PASSED [ 11%]
tests/test_individual.py::TestTask2::test_landing_news_dir_exists PASSED [ 14%]
tests/test_individual.py::TestTask2::test_minimum_5_news_files PASSED    [ 17%]
tests/test_individual.py::TestTask2::test_news_files_have_content PASSED [ 20%]
tests/test_individual.py::TestTask3::test_converted_files_have_content PASSED [ 22%]
tests/test_individual.py::TestTask3::test_has_markdown_files PASSED      [ 25%]
tests/test_individual.py::TestTask3::test_legal_and_news_both_converted PASSED [ 28%]
tests/test_individual.py::TestTask3::test_standardized_dir_exists PASSED [ 31%]
tests/test_individual.py::TestTask4::test_chunk_documents_produces_chunks PASSED [ 34%]
tests/test_individual.py::TestTask4::test_chunks_respect_size_limit PASSED [ 37%]
tests/test_individual.py::TestTask4::test_config_documented PASSED       [ 40%]
tests/test_individual.py::TestTask4::test_load_documents_returns_list PASSED [ 42%]
tests/test_individual.py::TestTask5::test_respects_top_k PASSED          [ 45%]
tests/test_individual.py::TestTask5::test_results_have_required_keys PASSED [ 48%]
tests/test_individual.py::TestTask5::test_results_sorted_descending PASSED [ 51%]
tests/test_individual.py::TestTask5::test_returns_list PASSED            [ 54%]
tests/test_individual.py::TestTask6::test_keyword_match_scores_higher PASSED [ 57%]
tests/test_individual.py::TestTask6::test_results_have_required_keys PASSED [ 60%]
tests/test_individual.py::TestTask6::test_results_sorted_descending PASSED [ 62%]
tests/test_individual.py::TestTask6::test_returns_list PASSED            [ 65%]
tests/test_individual.py::TestTask7::test_rerank_has_score PASSED        [ 68%]
tests/test_individual.py::TestTask7::test_rerank_respects_top_k PASSED   [ 71%]
tests/test_individual.py::TestTask7::test_rerank_returns_list PASSED     [ 74%]
tests/test_individual.py::TestTask8::test_function_exists PASSED         [ 77%]
tests/test_individual.py::TestTask8::test_returns_list_with_source_marker PASSED [ 80%]
tests/test_individual.py::TestTask9::test_fallback_logic_exists PASSED   [ 82%]
tests/test_individual.py::TestTask9::test_respects_top_k PASSED          [ 85%]
tests/test_individual.py::TestTask9::test_results_have_required_keys PASSED [ 88%]
tests/test_individual.py::TestTask9::test_retrieve_returns_list PASSED   [ 91%]
tests/test_individual.py::TestTask10::test_format_context_includes_source PASSED [ 94%]
tests/test_individual.py::TestTask10::test_generate_returns_dict_with_answer PASSED [ 97%]
tests/test_individual.py::TestTask10::test_reorder_function_exists PASSED [100%]

================== 35 passed in 75.73s (0:01:15) ===================
```
