from itemadapter import ItemAdapter
import pymysql
import csv
import os

## 读取到.csv文件里（使用 csv.writer 以避免逗号/换行导致列错位）
class BlogCsvPipeline:
    def open_spider(self, spider):
        self.filepath = "kaifu.csv"
        # 如果不存在则写表头
        self.f = open(self.filepath, mode="w", encoding="utf-8", newline="")
        self.writer = csv.writer(self.f)
        self.writer.writerow([
            "title","tag","classification","url","publish_time",
            "read_count","comment_count","like_count","favorite_count","content"
        ])

    def close_spider(self, spider):
        if hasattr(self, "f") and not self.f.closed:
            self.f.close()

    def process_item(self, item, spider):
        row = [
            item.get('title', ''),
            item.get('tag', ''),
            item.get('classification', ''),
            item.get('url', ''),
            item.get('publish_time', ''),
            item.get('read_count', 0),
            item.get('comment_count', 0),
            item.get('like_count', 0),
            item.get('favorite_count', 0),
            item.get('content', '').replace('\r', '').replace('\0', '')
        ]
        self.writer.writerow(row)
        return item


## 读取到mysql数据库里
class BlogMysqlPipeline:
    def open_spider(self, spider):
        # 为避免意外，建议将密码放到环境变量 DB_PASSWORD 中；若不存在则回退到 settings 中的配置
        import os
        from scrapy.utils.project import get_project_settings
        settings = get_project_settings()

        host = settings.get('MYSQL_HOST', 'localhost')
        port = settings.getint('MYSQL_PORT', 3306)
        user = settings.get('MYSQL_USER', 'root')
        password = os.getenv('DB_PASSWORD', settings.get('MYSQL_PASSWORD', 'root'))
        database = settings.get('MYSQL_DATABASE', 'kaifu')
        charset = settings.get('MYSQL_CHARSET', 'utf8mb4')

        self.conn = pymysql.connect(
            host=host, port=port, user=user, password=password, database=database, charset=charset
        )
        self.cursor = self.conn.cursor()

        # 确保表存在（与提供的SQL保持一致）
        create_sql = """
        CREATE TABLE IF NOT EXISTS kaifu_table (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255) NULL,
            tag TEXT NULL,
            classification VARCHAR(50) NULL,
            url VARCHAR(255) UNIQUE,
            publish_time VARCHAR(50) NULL,
            read_count INT NULL DEFAULT 0,
            comment_count INT NULL DEFAULT 0,
            like_count INT NULL DEFAULT 0,
            favorite_count INT NULL DEFAULT 0,
            content LONGTEXT NULL
        ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
        """
        self.cursor.execute(create_sql)
        self.conn.commit()

    def close_spider(self, spider):
        try:
            self.cursor.close()
        finally:
            self.conn.close()

    def process_item(self, item, spider):
        try:
            sql = ("""
                INSERT INTO kaifu_table(
                    title, tag, classification, url, publish_time,
                    read_count, comment_count, like_count, favorite_count, content
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON DUPLICATE KEY UPDATE
                    title = VALUES(title),
                    tag = VALUES(tag),
                    classification = VALUES(classification),
                    publish_time = VALUES(publish_time),
                    read_count = VALUES(read_count),
                    comment_count = VALUES(comment_count),
                    like_count = VALUES(like_count),
                    favorite_count = VALUES(favorite_count),
                    content = VALUES(content)
            """)
            self.cursor.execute(sql, (
                item.get('title'),
                item.get('tag'),
                item.get('classification'),
                item.get('url'),
                item.get('publish_time'),
                int(item.get('read_count', 0)),
                int(item.get('comment_count', 0)),
                int(item.get('like_count', 0)),
                int(item.get('favorite_count', 0)),
                item.get('content')
            ))
            self.conn.commit()
        except Exception as e:
            spider.logger.warning(f"一条数据保存出错: {e}; 回滚… url={item.get('url')}")
            self.conn.rollback()
        return item
