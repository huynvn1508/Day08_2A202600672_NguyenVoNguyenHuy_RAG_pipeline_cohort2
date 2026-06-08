from crawl4ai import AsyncWebCrawler

news_url = ['https://tuoitre.vn/video/khoi-to-tam-giam-ca-si-miu-le-ve-hanh-vi-to-chuc-su-dung-trai-phep-chat-ma-tuy-197641.htm',
            'https://vietnamnet.vn/clip-loi-khai-cua-ca-si-long-nhat-son-ngoc-minh-bi-bat-vi-lien-quan-ma-tuy-2517568.html',
            'https://vtv.vn/phap-luat/ca-si-chu-bin-bi-bat-vi-lien-quan-ma-tuy-20240607115007528.htm',
            'https://tiengchuong.chinhphu.vn/ca-si-chau-viet-cuong-su-dung-ma-tuy-3-lan-truoc-khi-khien-co-gai-tu-vong-11328023.htm',
            'https://thanhnien.vn/chuyen-an-bi-so-vn10-truy-to-nguoi-mau-an-tay-ca-si-chi-dan-truc-phuong-185260402125551927.htm',
            'https://tuoitre.vn/dien-vien-hai-huu-tin-bi-khoi-to-bat-tam-giam-vi-ma-tuy-20220617185327576.htm']


folder = "F:/Master Program/VinAI/Day08_RAG_pipeline_cohort2/data/landing/news"

async def crawl_article(url: str, output_dir: str):
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url=url)

    with open(os.path.join(output_dir, url.split('/')[-1] + ".html"), "w", encoding="utf-8") as f:
        f.write(result.html)
    