"""
Task 2 — Crawl bài báo về nghệ sĩ liên quan tới ma tuý.

Hướng dẫn:
    1. Crawl tối thiểu 5 bài báo từ các trang tin tức Việt Nam.
    2. Sử dụng Crawl4AI hoặc thư viện crawling tương tự.
    3. Lưu output vào data/landing/news/
    4. Mỗi bài lưu 1 file JSON với metadata (url, title, date_crawled, content).

Cài đặt:
    pip install crawl4ai
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data" / "landing" / "news"


def setup_directory():
    """Tạo thư mục data/landing/news/ nếu chưa có."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)


# TODO: Điền danh sách URL bài báo cần crawl
ARTICLE_URLS = [
    "https://thanhnien.vn/truy-to-ca-si-chi-dan-nguoi-mau-an-tay-co-tien-truc-phuong-185250421160803407.htm",
    "https://tuoitre.vn/khoi-to-ca-si-chi-dan-nguoi-mau-an-tay-nguyen-do-truc-phuong-20241114101416447.htm",
    "https://tuoitre.vn/dien-vien-huu-tin-bi-bat-vi-dung-ma-tuy-20220612133408169.htm",
    "https://tuoitre.vn/dien-vien-huu-tin-lanh-7-nam-6-thang-tu-vi-to-chuc-su-dung-ma-tuy-2023042808453472.htm",
    "https://tuoitre.vn/tam-giu-ca-si-chu-bin-de-lam-ro-hanh-vi-lien-quan-den-ma-tuy-20240606112952136.htm",
]


async def crawl_article(url: str) -> dict:
    """
    Crawl một bài báo và trả về dict chứa metadata + content.

    Returns:
        {
            "url": str,
            "title": str,
            "date_crawled": str (ISO format),
            "content_markdown": str
        }
    """
    import asyncio
    import requests
    from bs4 import BeautifulSoup

    title = "Unknown"
    content_markdown = ""
    date_crawled = datetime.now().isoformat()

    # 1. Try Crawl4AI
    try:
        from crawl4ai import AsyncWebCrawler
        async with AsyncWebCrawler() as crawler:
            result = await crawler.arun(url=url)
            if result and result.success and result.markdown:
                title = result.metadata.get("title") or "Unknown"
                content_markdown = result.markdown
                return {
                    "url": url,
                    "title": title,
                    "date_crawled": date_crawled,
                    "content_markdown": content_markdown,
                }
    except Exception as e:
        print(f"  [Crawl4AI Failed, trying fallback] Error: {e}")

    # 2. Fallback: requests + BeautifulSoup
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: requests.get(url, headers=headers, timeout=15)
        )
        response.raise_for_status()
        response.encoding = response.apparent_encoding

        soup = BeautifulSoup(response.text, "html.parser")

        # Extract title
        title_tag = soup.find("h1") or soup.find("title")
        if title_tag:
            title = title_tag.get_text().strip()

        # Extract content
        for script in soup(["script", "style", "nav", "header", "footer", "iframe"]):
            script.decompose()

        # Find article bodies
        article_body = soup.find(class_=lambda x: x and any(c in x.lower() for c in ["detail-content", "content-detail", "cms-body", "article-content", "post-content", "detail-cmain"]))
        if not article_body:
            article_body = soup.find("article")
        if not article_body:
            article_body = soup.find("body")

        paragraphs = []
        if article_body:
            for elem in article_body.find_all(["p", "h2", "h3", "h4"]):
                text = elem.get_text().strip()
                if text:
                    paragraphs.append(text)
        else:
            paragraphs = [p.get_text().strip() for p in soup.find_all("p") if p.get_text().strip()]

        content_markdown = "\n\n".join(paragraphs)

        if title == "Unknown" or not title:
            og_title = soup.find("meta", property="og:title")
            if og_title:
                title = og_title.get("content", "").strip()

    except Exception as fallback_err:
        print(f"  [Fallback Failed] Error: {fallback_err}")
        if not content_markdown:
            raise fallback_err

    return {
        "url": url,
        "title": title or "Unknown",
        "date_crawled": date_crawled,
        "content_markdown": content_markdown or "Empty content",
    }


async def crawl_all():
    """Crawl toàn bộ bài báo trong ARTICLE_URLS."""
    setup_directory()

    for i, url in enumerate(ARTICLE_URLS, 1):
        print(f"[{i}/{len(ARTICLE_URLS)}] Crawling: {url}")
        article = await crawl_article(url)

        # Lưu file JSON
        filename = f"article_{i:02d}.json"
        filepath = DATA_DIR / filename
        filepath.write_text(json.dumps(article, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  Saved: {filepath}")


if __name__ == "__main__":
    if not ARTICLE_URLS:
        print("⚠ Hãy điền ARTICLE_URLS trước khi chạy!")
        print("Gợi ý: tìm bài báo trên VnExpress, Tuổi Trẻ, Thanh Niên, ...")
    else:
        asyncio.run(crawl_all())
