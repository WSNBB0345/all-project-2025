import os
import sqlite3
import json
import time
from datetime import datetime, timezone
from itemadapter import ItemAdapter

from crawler.config import config

try:
    import pymysql
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False

try:
    import psycopg2
    POSTGRESQL_AVAILABLE = True
except ImportError:
    POSTGRESQL_AVAILABLE = False

class SQLitePipeline:
    """优化的SQLite数据库管道，支持批量插入和更好的错误处理"""

    def __init__(self):
        self.batch_size = config.database.sqlite_batch_size
        self.buffer = []
        self.db_path = config.get_sqlite_path()
        self.insert_count = 0
        self.error_count = 0
        self.start_time = None

    def open_spider(self, spider):
        self.start_time = time.time()
        try:
            # 确保输出目录存在
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

            self.conn = sqlite3.connect(
                self.db_path,
                check_same_thread=False,
                isolation_level=None,  # 自动提交模式
                timeout=30.0
            )
            self.conn.execute("PRAGMA foreign_keys = ON")
            self.conn.execute("PRAGMA journal_mode = WAL")  # 提高并发性能
            self.conn.execute("PRAGMA synchronous = NORMAL")  # 平衡性能和安全性
            self.conn.execute("PRAGMA cache_size = 10000")  # 增加缓存

            self.cur = self.conn.cursor()
            self.cur.execute(
                """CREATE TABLE IF NOT EXISTS articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    publish_time TEXT,
                    author TEXT,
                    url TEXT UNIQUE NOT NULL,
                    tags TEXT,
                    categories TEXT,
                    read_count INTEGER DEFAULT 0,
                    comment_count INTEGER DEFAULT 0,
                    content_html TEXT,
                    content_text TEXT,
                    source TEXT,
                    crawled_at TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )"""
            )

            # 创建索引提高查询性能
            self.cur.execute("CREATE INDEX IF NOT EXISTS idx_url ON articles(url)")
            self.cur.execute("CREATE INDEX IF NOT EXISTS idx_author ON articles(author)")
            self.cur.execute("CREATE INDEX IF NOT EXISTS idx_publish_time ON articles(publish_time)")
            self.cur.execute("CREATE INDEX IF NOT EXISTS idx_source ON articles(source)")

            spider.logger.info(f"SQLite database initialized at: {self.db_path}")

        except Exception as e:
            spider.logger.error(f"Failed to initialize SQLite database: {e}")
            raise

    def process_item(self, item, spider):
        try:
            a = ItemAdapter(item)

            # 数据验证
            if not a.get('title') or not a.get('url'):
                spider.logger.warning(f"Skipping item with missing required fields: {a.get('url', 'unknown')}")
                return item

            # 添加到批处理缓冲区
            self.buffer.append((
                a.get('title'),
                a.get('publish_time'),
                a.get('author'),
                a.get('url'),
                json.dumps(a.get('tags') or [], ensure_ascii=False),  # 使用JSON存储数组
                json.dumps(a.get('categories') or [], ensure_ascii=False),
                int(a.get('read_count') or 0),
                int(a.get('comment_count') or 0),
                a.get('content_html'),
                a.get('content_text'),
                a.get('source'),
                a.get('crawled_at') or datetime.now(timezone.utc).isoformat()
            ))

            # 达到批处理大小时执行插入
            if len(self.buffer) >= self.batch_size:
                self._flush_buffer(spider)

            return item

        except Exception as e:
            self.error_count += 1
            spider.logger.error(f"Error processing item {a.get('url', 'unknown')}: {e}")
            return item

    def _flush_buffer(self, spider):
        """批量插入缓冲区中的数据"""
        if not self.buffer:
            return

        try:
            self.cur.executemany(
                """INSERT OR REPLACE INTO articles
                (title, publish_time, author, url, tags, categories, read_count, comment_count,
                 content_html, content_text, source, crawled_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                self.buffer
            )
            self.insert_count += len(self.buffer)
            spider.logger.info(f"Inserted {len(self.buffer)} items into SQLite database (total: {self.insert_count})")
            self.buffer.clear()

        except Exception as e:
            self.error_count += 1
            spider.logger.error(f"Failed to insert batch into SQLite: {e}")
            self.buffer.clear()

    def close_spider(self, spider):
        try:
            # 处理剩余的缓冲区数据
            if self.buffer:
                self._flush_buffer(spider)

            if hasattr(self, 'conn'):
                self.conn.close()

            # 输出统计信息
            if self.start_time:
                elapsed = time.time() - self.start_time
                rate = self.insert_count / elapsed if elapsed > 0 else 0
                spider.logger.info(
                    f"SQLite pipeline completed: {self.insert_count} items inserted, "
                    f"{self.error_count} errors, {rate:.1f} items/sec"
                )

        except Exception as e:
            spider.logger.error(f"Error closing SQLite database: {e}")


class MySQLPipeline:
    """MySQL数据库管道"""

    def __init__(self):
        self.mysql_host = config.database.mysql_host
        self.mysql_port = config.database.mysql_port
        self.mysql_user = config.database.mysql_user
        self.mysql_password = config.database.mysql_password
        self.mysql_db = config.database.mysql_db
        self.mysql_charset = config.database.mysql_charset
        self.batch_size = config.database.mysql_batch_size
        self.buffer = []
        self.insert_count = 0
        self.error_count = 0
        self.start_time = None

    
    def open_spider(self, spider):
        self.start_time = time.time()
        if not MYSQL_AVAILABLE:
            raise ImportError("PyMySQL not installed. Run: pip install pymysql")

        try:
            self.conn = pymysql.connect(
                host=self.mysql_host,
                port=self.mysql_port,
                user=self.mysql_user,
                password=self.mysql_password,
                database=self.mysql_db,
                charset=self.mysql_charset,
                autocommit=True,
                connect_timeout=30,
                read_timeout=30,
                write_timeout=30
            )

            self.cur = self.conn.cursor()
            self.cur.execute("""
                CREATE TABLE IF NOT EXISTS articles (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(500) NOT NULL,
                    publish_time DATETIME,
                    author VARCHAR(100),
                    url VARCHAR(500) UNIQUE NOT NULL,
                    tags JSON,
                    categories JSON,
                    read_count INT DEFAULT 0,
                    comment_count INT DEFAULT 0,
                    content_html LONGTEXT,
                    content_text LONGTEXT,
                    source VARCHAR(50),
                    crawled_at DATETIME,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_url (url),
                    INDEX idx_author (author),
                    INDEX idx_publish_time (publish_time),
                    INDEX idx_source (source)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            spider.logger.info(f"MySQL database connected: {self.mysql_host}:{self.mysql_port}/{self.mysql_db}")

        except Exception as e:
            spider.logger.error(f"Failed to connect to MySQL: {e}")
            raise

    def process_item(self, item, spider):
        try:
            a = ItemAdapter(item)

            if not a.get('title') or not a.get('url'):
                spider.logger.warning(f"Skipping item with missing required fields: {a.get('url', 'unknown')}")
                return item

            # 处理时间格式
            publish_time = a.get('publish_time')
            if publish_time:
                try:
                    publish_time = datetime.fromisoformat(publish_time.replace('Z', '+00:00'))
                except:
                    publish_time = None

            crawled_at = a.get('crawled_at')
            if crawled_at:
                try:
                    crawled_at = datetime.fromisoformat(crawled_at.replace('Z', '+00:00'))
                except:
                    crawled_at = datetime.now(timezone.utc)

            self.buffer.append((
                a.get('title'),
                publish_time,
                a.get('author'),
                a.get('url'),
                json.dumps(a.get('tags') or [], ensure_ascii=False),
                json.dumps(a.get('categories') or [], ensure_ascii=False),
                int(a.get('read_count') or 0),
                int(a.get('comment_count') or 0),
                a.get('content_html'),
                a.get('content_text'),
                a.get('source'),
                crawled_at
            ))

            if len(self.buffer) >= self.batch_size:
                self._flush_buffer(spider)

            return item

        except Exception as e:
            spider.logger.error(f"Error processing item for MySQL {a.get('url', 'unknown')}: {e}")
            return item

    def _flush_buffer(self, spider):
        if not self.buffer:
            return

        try:
            self.cur.executemany("""
                INSERT INTO articles
                (title, publish_time, author, url, tags, categories, read_count, comment_count,
                 content_html, content_text, source, crawled_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                title=VALUES(title), publish_time=VALUES(publish_time), author=VALUES(author),
                tags=VALUES(tags), categories=VALUES(categories), read_count=VALUES(read_count),
                comment_count=VALUES(comment_count), content_html=VALUES(content_html),
                content_text=VALUES(content_text), crawled_at=VALUES(crawled_at)
            """, self.buffer)

            spider.logger.info(f"Inserted {len(self.buffer)} items into MySQL database")
            self.buffer.clear()

        except Exception as e:
            spider.logger.error(f"Failed to insert batch into MySQL: {e}")
            self.buffer.clear()

    def close_spider(self, spider):
        try:
            if self.buffer:
                self._flush_buffer(spider)

            if hasattr(self, 'conn'):
                self.conn.close()

            # 输出统计信息
            if self.start_time:
                elapsed = time.time() - self.start_time
                rate = self.insert_count / elapsed if elapsed > 0 else 0
                spider.logger.info(
                    f"MySQL pipeline completed: {self.insert_count} items inserted, "
                    f"{self.error_count} errors, {rate:.1f} items/sec"
                )

        except Exception as e:
            spider.logger.error(f"Error closing MySQL database: {e}")


class PostgreSQLPipeline:
    """PostgreSQL数据库管道"""

    def __init__(self):
        self.pg_host = config.database.postgresql_host
        self.pg_port = config.database.postgresql_port
        self.pg_user = config.database.postgresql_user
        self.pg_password = config.database.postgresql_password
        self.pg_database = config.database.postgresql_database
        self.batch_size = config.database.postgresql_batch_size
        self.buffer = []
        self.insert_count = 0
        self.error_count = 0
        self.start_time = None

    def open_spider(self, spider):
        self.start_time = time.time()
        if not POSTGRESQL_AVAILABLE:
            raise ImportError("psycopg2 not installed. Run: pip install psycopg2-binary")

        try:
            self.conn = psycopg2.connect(
                host=self.pg_host,
                port=self.pg_port,
                user=self.pg_user,
                password=self.pg_password,
                database=self.pg_database,
                connect_timeout=30
            )
            self.conn.autocommit = True

            self.cur = self.conn.cursor()
            self.cur.execute("""
                CREATE TABLE IF NOT EXISTS articles (
                    id SERIAL PRIMARY KEY,
                    title VARCHAR(500) NOT NULL,
                    publish_time TIMESTAMP,
                    author VARCHAR(100),
                    url VARCHAR(500) UNIQUE NOT NULL,
                    tags JSONB,
                    categories JSONB,
                    read_count INTEGER DEFAULT 0,
                    comment_count INTEGER DEFAULT 0,
                    content_html TEXT,
                    content_text TEXT,
                    source VARCHAR(50),
                    crawled_at TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # 创建索引
            self.cur.execute("CREATE INDEX IF NOT EXISTS idx_articles_url ON articles(url)")
            self.cur.execute("CREATE INDEX IF NOT EXISTS idx_articles_author ON articles(author)")
            self.cur.execute("CREATE INDEX IF NOT EXISTS idx_articles_publish_time ON articles(publish_time)")
            self.cur.execute("CREATE INDEX IF NOT EXISTS idx_articles_source ON articles(source)")

            spider.logger.info(f"PostgreSQL database connected: {self.pg_host}:{self.pg_port}/{self.pg_database}")

        except Exception as e:
            spider.logger.error(f"Failed to connect to PostgreSQL: {e}")
            raise

    def process_item(self, item, spider):
        try:
            a = ItemAdapter(item)

            if not a.get('title') or not a.get('url'):
                spider.logger.warning(f"Skipping item with missing required fields: {a.get('url', 'unknown')}")
                return item

            # 处理时间格式
            publish_time = a.get('publish_time')
            if publish_time:
                try:
                    publish_time = datetime.fromisoformat(publish_time.replace('Z', '+00:00'))
                except:
                    publish_time = None

            crawled_at = a.get('crawled_at')
            if crawled_at:
                try:
                    crawled_at = datetime.fromisoformat(crawled_at.replace('Z', '+00:00'))
                except:
                    crawled_at = datetime.now(timezone.utc)

            self.buffer.append((
                a.get('title'),
                publish_time,
                a.get('author'),
                a.get('url'),
                json.dumps(a.get('tags') or []),
                json.dumps(a.get('categories') or []),
                int(a.get('read_count') or 0),
                int(a.get('comment_count') or 0),
                a.get('content_html'),
                a.get('content_text'),
                a.get('source'),
                crawled_at
            ))

            if len(self.buffer) >= self.batch_size:
                self._flush_buffer(spider)

            return item

        except Exception as e:
            spider.logger.error(f"Error processing item for PostgreSQL {a.get('url', 'unknown')}: {e}")
            return item

    def _flush_buffer(self, spider):
        if not self.buffer:
            return

        try:
            self.cur.executemany("""
                INSERT INTO articles
                (title, publish_time, author, url, tags, categories, read_count, comment_count,
                 content_html, content_text, source, crawled_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (url) DO UPDATE SET
                title=EXCLUDED.title, publish_time=EXCLUDED.publish_time, author=EXCLUDED.author,
                tags=EXCLUDED.tags, categories=EXCLUDED.categories, read_count=EXCLUDED.read_count,
                comment_count=EXCLUDED.comment_count, content_html=EXCLUDED.content_html,
                content_text=EXCLUDED.content_text, crawled_at=EXCLUDED.crawled_at
            """, self.buffer)

            spider.logger.info(f"Inserted {len(self.buffer)} items into PostgreSQL database")
            self.buffer.clear()

        except Exception as e:
            spider.logger.error(f"Failed to insert batch into PostgreSQL: {e}")
            self.buffer.clear()

    def close_spider(self, spider):
        try:
            if self.buffer:
                self._flush_buffer(spider)

            if hasattr(self, 'conn'):
                self.conn.close()

            # 输出统计信息
            if self.start_time:
                elapsed = time.time() - self.start_time
                rate = self.insert_count / elapsed if elapsed > 0 else 0
                spider.logger.info(
                    f"PostgreSQL pipeline completed: {self.insert_count} items inserted, "
                    f"{self.error_count} errors, {rate:.1f} items/sec"
                )

        except Exception as e:
            spider.logger.error(f"Error closing PostgreSQL database: {e}")
