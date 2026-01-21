BOT_NAME = "blog"

SPIDER_MODULES = ["blog.spiders"]
NEWSPIDER_MODULE = "blog.spiders"

# 遵守 robots（新浪博客允许抓取列表与内容页，若出现限制，可设为 False）
ROBOTSTXT_OBEY = True

# 并发与延迟（对目标站点友好）
CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 1

ITEM_PIPELINES = {
   "blog.pipelines.BlogCsvPipeline": 400,
   "blog.pipelines.BlogMysqlPipeline": 300,
}

REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"

USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'

# 在成功爬取到 120 个 Item 后，自动关闭爬虫
CLOSESPIDER_ITEMCOUNT = 120

LOG_LEVEL = "WARNING"

# ===== MySQL 连接配置（更安全：密码可通过环境变量 DB_PASSWORD 注入） =====
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
# 建议不在这里硬编码密码，运行时 export DB_PASSWORD=xxx
MYSQL_PASSWORD = "_Hmj20050821"
MYSQL_DATABASE = "kaifu"
MYSQL_CHARSET = "utf8mb4"
