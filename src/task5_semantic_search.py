"""
Task 5 — Semantic Search Module.

Viết module tìm kiếm ngữ nghĩa (dense retrieval) trên vector store.

Yêu cầu:
    - Input: query string + top_k
    - Output: danh sách chunks có score, sorted descending
    - Phải tương thích với embedding model và vector store ở Task 4
"""


def semantic_search(query: str, top_k: int = 10) -> list[dict]:
    """
    Tìm kiếm ngữ nghĩa sử dụng vector similarity.

    Args:
        query: Câu truy vấn
        top_k: Số lượng kết quả tối đa

    Returns:
        List of {
            'content': str,      # Nội dung chunk
            'score': float,      # Cosine similarity score
            'metadata': dict     # source, doc_type, chunk_index
        }
        Sorted by score descending.
    """
    import json
    import numpy as np
    from pathlib import Path
    from sentence_transformers import SentenceTransformer

    vectorstore_path = Path(__file__).parent.parent / "data" / "vectorstore.json"
    if not vectorstore_path.exists():
        return []

    chunks = json.loads(vectorstore_path.read_text(encoding="utf-8"))
    if not chunks:
        return []

    # 1. Embed query
    import os
    from dotenv import load_dotenv
    load_dotenv()
    from openai import OpenAI

    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        api_key = api_key.strip().strip("'").strip('"')
    if not api_key or api_key.startswith("sk-xxx"):
        raise ValueError("OPENAI_API_KEY is not set or is a placeholder in .env file.")

    client = OpenAI(api_key=api_key)
    response = client.embeddings.create(
        input=[query],
        model="text-embedding-3-small"
    )
    query_embedding = response.data[0].embedding

    # 2. Compute cosine similarity against all stored embeddings
    results = []
    for chunk in chunks:
        emb = np.array(chunk["embedding"])
        norm_query = np.linalg.norm(query_embedding)
        norm_emb = np.linalg.norm(emb)
        if norm_query > 0 and norm_emb > 0:
            score = np.dot(query_embedding, emb) / (norm_query * norm_emb)
        else:
            score = 0.0

        results.append({
            "content": chunk["content"],
            "score": float(score),
            "metadata": chunk["metadata"]
        })

    # Sort descending by score
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]


if __name__ == "__main__":
    # Test
    results = semantic_search("hình phạt cho tội tàng trữ ma tuý", top_k=5)
    for r in results:
        print(f"[{r['score']:.3f}] {r['content'][:100]}...")
