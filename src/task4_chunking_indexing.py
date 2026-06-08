"""
Task 4 — Chunking & Indexing vào Vector Store.

Hướng dẫn:
    1. Đọc toàn bộ markdown files từ data/standardized/
    2. Chọn 1 chunking strategy (giải thích lý do)
    3. Chọn 1 embedding model (giải thích lý do)
    4. Index vào vector store (Weaviate khuyến cáo)

Chunking options (langchain-text-splitters):
    - RecursiveCharacterTextSplitter: an toàn, phổ biến
    - MarkdownHeaderTextSplitter: tốt cho file có heading
    - SemanticChunker: dùng embedding để tách (nâng cao)

Embedding model options:
    - sentence-transformers/all-MiniLM-L6-v2 (384 dim, nhẹ)
    - BAAI/bge-m3 (1024 dim, multilingual, tốt cho tiếng Việt)
    - OpenAI text-embedding-3-small (1536 dim, API)

Vector store options:
    - Weaviate (khuyến cáo: hỗ trợ hybrid search built-in)
    - ChromaDB (đơn giản, local)
    - FAISS (chỉ dense search)

Cài đặt:
    pip install langchain-text-splitters sentence-transformers weaviate-client
"""

from pathlib import Path

STANDARDIZED_DIR = Path(__file__).parent.parent / "data" / "standardized"


# =============================================================================
# CONFIGURATION — Giải thích lựa chọn của bạn trong comment
# =============================================================================

# Chọn chunking strategy và giải thích vì sao:
# - CHUNK_SIZE = 500 ký tự (khoảng 100-150 từ): Giúp mỗi chunk tập trung vào một ý chính,
#   phù hợp với các điều luật ngắn hoặc đoạn tin tức, đồng thời giảm nhiễu khi retrieval.
# - CHUNK_OVERLAP = 50 ký tự (khoảng 10% chunk size): Để đảm bảo không mất thông tin ngữ cảnh
#   giữa các ranh giới cắt chunk.
# - CHUNKING_METHOD: Dùng "recursive" (RecursiveCharacterTextSplitter) vì nó là thuật toán
#   cắt thông minh, ưu tiên cắt theo paragraph (\n\n), line (\n), câu (.), từ ( )
#   giúp giữ nguyên cấu trúc văn bản tự nhiên nhất có thể.
CHUNK_SIZE = 500        # Vì sao chọn 500? Giúp giữ thông tin cô đọng, vừa đủ một ý luật hoặc tin tức.
CHUNK_OVERLAP = 50      # Vì sao chọn 50? Để tránh mất ngữ cảnh ở biên của các chunks.
CHUNKING_METHOD = "recursive"  # "recursive" | "markdown_header" | "semantic"

# Chọn embedding model và giải thích:
# Sử dụng OpenAI text-embedding-3-small (1536 dimensions) theo yêu cầu của người dùng.
EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIM = 1536

# TODO: Chọn vector store
VECTOR_STORE = "weaviate"  # "weaviate" | "chromadb" | "faiss"


# =============================================================================
# IMPLEMENTATION
# =============================================================================

def load_documents() -> list[dict]:
    """
    Đọc toàn bộ markdown files từ data/standardized/.

    Returns:
        List of {'content': str, 'metadata': {'source': str, 'type': str}}
    """
    documents = []
    if not STANDARDIZED_DIR.exists():
        return documents

    for md_file in STANDARDIZED_DIR.rglob("*.md"):
        content = md_file.read_text(encoding="utf-8")
        doc_type = "legal" if "legal" in str(md_file) else "news"
        documents.append({
            "content": content,
            "metadata": {"source": md_file.name, "type": doc_type}
        })
    return documents


def chunk_documents(documents: list[dict]) -> list[dict]:
    """
    Chunk documents theo strategy đã chọn.

    Returns:
        List of {'content': str, 'metadata': dict} — mỗi item là 1 chunk
    """
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    chunks = []
    for doc in documents:
        splits = splitter.split_text(doc["content"])
        for i, chunk_text in enumerate(splits):
            chunks.append({
                "content": chunk_text,
                "metadata": {**doc["metadata"], "chunk_index": i}
            })
    return chunks


def embed_chunks(chunks: list[dict]) -> list[dict]:
    """
    Embed toàn bộ chunks bằng model đã chọn.

    Returns:
        Mỗi chunk dict được thêm key 'embedding': list[float]
    """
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
    texts = [c["content"] for c in chunks]

    embeddings = []
    batch_size = 100
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        response = client.embeddings.create(
            input=batch,
            model=EMBEDDING_MODEL
        )
        embeddings.extend([data.embedding for data in response.data])

    for chunk, emb in zip(chunks, embeddings):
        chunk["embedding"] = emb
    return chunks


def index_to_vectorstore(chunks: list[dict]):
    """
    Lưu chunks vào vector store đã chọn.
    """
    import json
    vectorstore_path = Path(__file__).parent.parent / "data" / "vectorstore.json"
    vectorstore_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Lưu vector store dạng file JSON cục bộ
    vectorstore_path.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")


def run_pipeline():
    """Chạy toàn bộ pipeline: load → chunk → embed → index."""
    print("=" * 50)
    print("Task 4: Chunking & Indexing")
    print(f"  Chunking: {CHUNKING_METHOD} (size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})")
    print(f"  Embedding: {EMBEDDING_MODEL} (dim={EMBEDDING_DIM})")
    print(f"  Vector Store: {VECTOR_STORE}")
    print("=" * 50)

    docs = load_documents()
    print(f"\n[OK] Loaded {len(docs)} documents")

    chunks = chunk_documents(docs)
    print(f"[OK] Created {len(chunks)} chunks")

    chunks = embed_chunks(chunks)
    print(f"[OK] Embedded {len(chunks)} chunks")

    index_to_vectorstore(chunks)
    print("[OK] Indexed to vector store")


if __name__ == "__main__":
    run_pipeline()
