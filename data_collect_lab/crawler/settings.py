BOT_NAME = "crawler"

SPIDER_MODULES = ["crawler.spiders"]
NEWSPIDER_MODULE = "crawler.spiders"

# 导入配置
from crawler.config import config

# 遵守robots协议
ROBOTSTXT_OBEY = config.spider.obey_robots

# 并发和延迟设置（从配置文件读取）
CONCURRENT_REQUESTS = config.spider.concurrent_requests
CONCURRENT_REQUESTS_PER_DOMAIN = 8
DOWNLOAD_DELAY = config.spider.download_delay
RANDOMIZE_DOWNLOAD_DELAY = config.spider.randomize_download_delay

# 自动限速设置
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = config.spider.download_delay
AUTOTHROTTLE_MAX_DELAY = 5.0
AUTOTHROTTLE_TARGET_CONCURRENCY = 2.0
AUTOTHROTTLE_DEBUG = False

# 重试设置
RETRY_ENABLED = True
RETRY_TIMES = config.spider.retry_times
RETRY_HTTP_CODES = config.spider.retry_http_codes

# 请求超时设置
DOWNLOAD_TIMEOUT = config.spider.timeout

# 请求头设置
DEFAULT_REQUEST_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}

# 数据库配置 - 从配置文件读取
ITEM_PIPELINES = {
    "crawler.pipelines.SQLitePipeline": 300,
    # "crawler.pipelines.MySQLPipeline": 301,      # 取消注释启用MySQL
    # "crawler.pipelines.PostgreSQLPipeline": 302, # 取消注释启用PostgreSQL
}

# MySQL 数据库配置（从配置文件读取）
MYSQL_HOST = config.database.mysql_host
MYSQL_PORT = config.database.mysql_port
MYSQL_USER = config.database.mysql_user
MYSQL_PASSWORD = config.database.mysql_password
MYSQL_DB = config.database.mysql_db
MYSQL_CHARSET = config.database.mysql_charset

# PostgreSQL 数据库配置（从配置文件读取）
POSTGRESQL_HOST = config.database.postgresql_host
POSTGRESQL_PORT = config.database.postgresql_port
POSTGRESQL_USER = config.database.postgresql_user
POSTGRESQL_PASSWORD = config.database.postgresql_password
POSTGRESQL_DATABASE = config.database.postgresql_database

# 下载器中间件
DOWNLOADER_MIDDLEWARES = {
    "crawler.middlewares.RandomUserAgentMiddleware": 400,
    "scrapy.downloadermiddlewares.retry.RetryMiddleware": 550,
}

# 扩展配置
EXTENSIONS = {
    'scrapy.extensions.logstats.LogStats': None,
}

# 导出设置
FEED_EXPORT_ENCODING = "utf-8-sig"
FEED_EXPORT_FIELDS = [
    "title", "publish_time", "author", "url", "tags", "categories",
    "read_count", "comment_count", "content_text", "source", "crawled_at"
]

# 日志设置
LOG_LEVEL = "INFO"
LOG_ENABLED = True
LOG_FILE = None

# 缓存设置（可选，开发时启用）
# HTTPCACHE_ENABLED = True
# HTTPCACHE_EXPIRATION_SECS = 3600
# HTTPCACHE_DIR = "httpcache"

# 统计扩展
STATS_CLASS = 'scrapy.statscollectors.MemoryStatsCollector'

# 关闭Telnet控制台（提高安全性）
TELNETCONSOLE_ENABLED = False
