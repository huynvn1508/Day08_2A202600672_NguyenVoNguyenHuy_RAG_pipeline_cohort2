"""
Task 8 — PageIndex Vectorless RAG.

Đăng ký tài khoản tại: https://pageindex.ai/
SDK & sample code: https://github.com/VectifyAI/PageIndex

PageIndex cho phép RAG mà không cần vector store — sử dụng
structural understanding của document thay vì embedding.

Cài đặt:
    pip install pageindex

Hướng dẫn:
    1. Đăng ký account tại pageindex.ai
    2. Lấy API key
    3. Upload documents
    4. Query sử dụng PageIndex API
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

PAGEINDEX_API_KEY = os.getenv("PAGEINDEX_API_KEY", "")
if PAGEINDEX_API_KEY:
    PAGEINDEX_API_KEY = PAGEINDEX_API_KEY.strip().strip("'").strip('"')

LEGAL_DIR = Path(__file__).parent.parent / "data" / "landing" / "legal"


def upload_documents():
    """
    Upload toàn bộ raw PDF documents lên PageIndex.
    """
    if not PAGEINDEX_API_KEY or PAGEINDEX_API_KEY.startswith("pi_"):
        raise ValueError("Invalid or missing PAGEINDEX_API_KEY. Please set it in .env")

    from pageindex import PageIndexClient

    pi = PageIndexClient(api_key=PAGEINDEX_API_KEY)

    for pdf_file in LEGAL_DIR.rglob("*.pdf"):
        try:
            res = pi.submit_document(file_path=str(pdf_file))
            print(f"  ✓ Submitted: {pdf_file.name} (Doc ID: {res.get('doc_id')})")
        except Exception as e:
            print(f"  ✗ Failed to upload {pdf_file.name}: {e}")


def pageindex_search(query: str, top_k: int = 5) -> list[dict]:
    """
    Vectorless retrieval sử dụng PageIndex.
    Dùng làm fallback khi hybrid search không có kết quả tốt.

    Args:
        query: Câu truy vấn
        top_k: Số lượng kết quả tối đa

    Returns:
        List of {
            'content': str,
            'score': float,
            'metadata': dict,
            'source': 'pageindex'   # Đánh dấu nguồn retrieval
        }
    """
    if not PAGEINDEX_API_KEY or PAGEINDEX_API_KEY.startswith("pi_"):
        raise ValueError("Invalid or missing PAGEINDEX_API_KEY. Please set it in .env")

    from pageindex import PageIndexClient

    pi = PageIndexClient(api_key=PAGEINDEX_API_KEY)

    # Lấy danh sách tài liệu từ PageIndex để truy vấn
    docs_res = pi.list_documents(limit=50)
    documents = docs_res.get("documents", [])
    if not documents:
        print("  ⚠ No documents found on PageIndex. Please run upload_documents first.")
        return []

    doc_ids = [doc["id"] for doc in documents]
    results = []

    # Truy vấn tối đa 3 tài liệu đầu tiên
    for doc_id in doc_ids[:3]:
        try:
            res_query = pi.submit_query(doc_id=doc_id, query=query)
            ret_id = res_query.get("retrieval_id")
            if ret_id:
                import time
                for _ in range(10):  # Thử tối đa 10 lần (10 giây)
                    ret_res = pi.get_retrieval(retrieval_id=ret_id)
                    if ret_res.get("status") == "completed":
                        nodes = ret_res.get("nodes", []) or ret_res.get("results", []) or ret_res.get("blocks", [])
                        for node in nodes:
                            content = node.get("text", "") or node.get("content", "")
                            score = node.get("score", 0.0)
                            metadata = node.get("metadata", {}) or {
                                "node_id": node.get("node_id"),
                                "page_index": node.get("page_index")
                            }
                            results.append({
                                "content": content,
                                "score": float(score),
                                "metadata": metadata,
                                "source": "pageindex"
                            })
                        break
                    elif ret_res.get("status") == "failed":
                        break
                    time.sleep(1)
        except Exception as e:
            print(f"  PageIndex retrieval error for doc {doc_id}: {e}")

    # Sắp xếp kết quả theo score giảm dần
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]


if __name__ == "__main__":
    if not PAGEINDEX_API_KEY:
        print("⚠ Hãy set PAGEINDEX_API_KEY trong file .env")
        print("  Đăng ký tại: https://pageindex.ai/")
    else:
        print("Uploading documents...")
        upload_documents()

        print("\nTest query:")
        results = pageindex_search("hình phạt sử dụng ma tuý", top_k=3)
        for r in results:
            print(f"[{r['score']:.3f}] {r['content'][:100]}...")
