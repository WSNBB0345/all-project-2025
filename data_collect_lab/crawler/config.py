"""
爬虫配置文件
"""
import os
from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass
class SpiderConfig:
    """爬虫基础配置"""
    name: str = "sina_kaifulee"
    allowed_domains: List[str] = None
    base_url: str = "http://blog.sina.com.cn/kaifulee"

    # 默认参数
    default_max_items: int = 120
    default_max_pages: int = 200
    default_author: str = "李开复"

    # 性能配置
    concurrent_requests: int = 16
    download_delay: float = 0.3
    randomize_download_delay: bool = True
    retry_times: int = 3
    retry_http_codes: List[int] = None

    # 请求配置
    timeout: int = 30
    obey_robots: bool = True

    def __post_init__(self):
        if self.allowed_domains is None:
            self.allowed_domains = ["blog.sina.com.cn"]
        if self.retry_http_codes is None:
            self.retry_http_codes = [500, 502, 503, 504, 408, 429]


@dataclass
class SelectorConfig:
    """页面选择器配置"""

    # 标题选择器
    title_selectors: List[str] = None

    # 时间选择器
    time_selectors: List[str] = None
    time_meta_selectors: List[str] = None

    # 内容容器选择器
    content_selectors: List[str] = None

    # 标签和分类选择器
    tag_selectors: List[str] = None
    category_selectors: List[str] = None

    # 需要移除的元素
    remove_selectors: List[str] = None

    # 详情页链接匹配模式
    detail_link_pattern: str = r'/s/blog_[^\"]+?\.html'

    def __post_init__(self):
        if self.title_selectors is None:
            self.title_selectors = [
                "#articleBodyTitle",
                "h2.titName",
                "h2.tit",
                "h1"
            ]

        if self.time_selectors is None:
            self.time_selectors = [
                "#pub_time",
                ".time.SG_txtc",
                ".article-a__time",
                ".time"
            ]

        if self.time_meta_selectors is None:
            self.time_meta_selectors = [
                'meta[property="article:published_time"]',
                'meta[name="weibo:article:create_at"]'
            ]

        if self.content_selectors is None:
            self.content_selectors = [
                "#sina_keyword_ad_area2",
                "#articleBody",
                ".articalContent",
                ".articalContentNew"
            ]

        if self.tag_selectors is None:
            self.tag_selectors = [
                ".blog_tag a",
                ".tag a"
            ]

        if self.category_selectors is None:
            self.category_selectors = [
                ".blog_class a",
                ".category a"
            ]

        if self.remove_selectors is None:
            self.remove_selectors = [
                "script",
                "style",
                ".shareUp",
                ".turnBoxzz",
                ".articalFooter",
                ".SG_j_linedot1"
            ]


@dataclass
class DataExtractionConfig:
    """数据提取配置"""

    # 阅读/评论数匹配模式
    read_count_patterns: List[str] = None
    comment_count_patterns: List[str] = None

    # 作者信息匹配模式
    author_pattern: str = r"作者[:：]\s*([^\s·|]+)"

    # 数据验证配置
    min_title_length: int = 5
    min_content_length: int = 100
    max_tags_count: int = 20
    max_categories_count: int = 10

    def __post_init__(self):
        if self.read_count_patterns is None:
            self.read_count_patterns = [
                r"阅读\(?(\d+)\)?",
                r"浏览[：:]?\s*(\d+)",
                r"(\d+)\s*次阅读",
                r"阅读\s*(\d+)"
            ]

        if self.comment_count_patterns is None:
            self.comment_count_patterns = [
                r"评论\(?(\d+)\)?",
                r"评论[：:]?\s*(\d+)",
                r"(\d+)\s*条评论",
                r"评论\s*(\d+)"
            ]


@dataclass
class DatabaseConfig:
    """数据库配置"""

    # SQLite配置
    sqlite_db_dir: str = "output"
    sqlite_db_name: str = "articles.db"
    sqlite_batch_size: int = 100

    # MySQL配置
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "root"
    mysql_password: str = ""
    mysql_db: str = "crawler_db"
    mysql_charset: str = "utf8mb4"
    mysql_batch_size: int = 100

    # PostgreSQL配置
    postgresql_host: str = "localhost"
    postgresql_port: int = 5432
    postgresql_user: str = "postgres"
    postgresql_password: str = ""
    postgresql_database: str = "crawler_db"
    postgresql_batch_size: int = 100


class Config:
    """总配置类"""

    def __init__(self):
        self.spider = SpiderConfig()
        self.selectors = SelectorConfig()
        self.extraction = DataExtractionConfig()
        self.database = DatabaseConfig()

    def get_output_dir(self) -> str:
        """获取输出目录路径"""
        base_dir = os.path.dirname(os.path.dirname(__file__))
        output_dir = os.path.join(base_dir, self.database.sqlite_db_dir)
        os.makedirs(output_dir, exist_ok=True)
        return output_dir

    def get_sqlite_path(self) -> str:
        """获取SQLite数据库路径"""
        return os.path.join(self.get_output_dir(), self.database.sqlite_db_name)


# 全局配置实例
config = Config()