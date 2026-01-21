# 数据库连接配置指南

项目已升级支持多种数据库连接方式，包括 SQLite、MySQL 和 PostgreSQL。

## 🗄️ 数据库选项

### 1. SQLite（默认，推荐用于开发和小规模项目）
- **优势**: 无需安装服务器，文件型数据库，配置简单
- **适用**: 开发环境、小规模数据、单机部署
- **配置**: 无需额外配置，默认启用

### 2. MySQL
- **优势**: 成熟稳定，支持大规模数据，广泛使用
- **适用**: 生产环境、大规模数据、高并发场景

### 3. PostgreSQL
- **优势**: 功能强大，支持JSON字段，高级查询能力
- **适用**: 复杂数据处理、需要高级功能的场景

## ⚙️ 配置方法

### 使用 SQLite（当前默认）
```bash
# 直接运行，数据存储在 output/articles.db
scrapy crawl sina_kaifulee
```

### 切换到 MySQL
1. **安装 MySQL 驱动**:
   ```bash
   pip install pymysql
   ```

2. **创建数据库**:
   ```sql
   CREATE DATABASE crawler_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

3. **修改 `crawler/settings.py`**:
   ```python
   ITEM_PIPELINES = {
       # "crawler.pipelines.SQLitePipeline": 300,  # 注释掉SQLite
       "crawler.pipelines.MySQLPipeline": 301,     # 启用MySQL
   }

   # 更新MySQL连接参数
   MYSQL_HOST = 'localhost'
   MYSQL_PORT = 3306
   MYSQL_USER = 'your_username'
   MYSQL_PASSWORD = 'your_password'
   MYSQL_DB = 'crawler_db'
   ```

### 切换到 PostgreSQL
1. **安装 PostgreSQL 驱动**:
   ```bash
   pip install psycopg2-binary
   ```

2. **创建数据库**:
   ```sql
   CREATE DATABASE crawler_db;
   ```

3. **修改 `crawler/settings.py`**:
   ```python
   ITEM_PIPELINES = {
       # "crawler.pipelines.SQLitePipeline": 300,    # 注释掉SQLite
       "crawler.pipelines.PostgreSQLPipeline": 302, # 启用PostgreSQL
   }

   # 更新PostgreSQL连接参数
   POSTGRESQL_HOST = 'localhost'
   POSTGRESQL_PORT = 5432
   POSTGRESQL_USER = 'your_username'
   POSTGRESQL_PASSWORD = 'your_password'
   POSTGRESQL_DATABASE = 'crawler_db'
   ```

## 🔧 高级配置

### 同时使用多个数据库
```python
ITEM_PIPELINES = {
    "crawler.pipelines.SQLitePipeline": 300,      # 本地备份
    "crawler.pipelines.MySQLPipeline": 301,       # 主数据库
}
```

### 环境变量配置（推荐生产环境）
```bash
# 设置环境变量
export MYSQL_HOST=your-mysql-server.com
export MYSQL_USER=your_username
export MYSQL_PASSWORD=your_password
export MYSQL_DB=production_crawler_db
```

然后在 `settings.py` 中:
```python
import os

MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
MYSQL_USER = os.getenv('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
MYSQL_DB = os.getenv('MYSQL_DB', 'crawler_db')
```

## 📊 数据库表结构

所有数据库都会自动创建以下表结构：

```sql
-- 文章表
CREATE TABLE articles (
    id INTEGER/INT/SERIAL PRIMARY KEY,
    title TEXT/VARCHAR(500) NOT NULL,
    publish_time TEXT/DATETIME/TIMESTAMP,
    author TEXT/VARCHAR(100),
    url TEXT/VARCHAR(500) UNIQUE NOT NULL,
    tags TEXT/JSON/JSONB,              -- 标签（JSON格式）
    categories TEXT/JSON/JSONB,        -- 分类（JSON格式）
    read_count INTEGER/INT DEFAULT 0,
    comment_count INTEGER/INT DEFAULT 0,
    content_html TEXT/LONGTEXT,
    content_text TEXT/LONGTEXT,
    source TEXT/VARCHAR(50),
    crawled_at TEXT/DATETIME/TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 自动创建的索引
CREATE INDEX idx_url ON articles(url);
CREATE INDEX idx_author ON articles(author);
CREATE INDEX idx_publish_time ON articles(publish_time);
```

## 🚀 运行命令

### 仅使用数据库（不生成CSV）
```bash
scrapy crawl sina_kaifulee
```

### 同时输出CSV和数据库
```bash
scrapy crawl sina_kaifulee -O output/articles.csv
```

### 自定义抓取数量
```bash
scrapy crawl sina_kaifulee -a max_items=200
```

## 🔍 数据查询示例

### SQLite
```bash
sqlite3 output/articles.db "SELECT title, author, publish_time FROM articles LIMIT 5;"
```

### MySQL
```sql
USE crawler_db;
SELECT title, author, publish_time FROM articles LIMIT 5;
SELECT COUNT(*) as total_articles FROM articles;
```

### PostgreSQL
```sql
\c crawler_db;
SELECT title, author, publish_time FROM articles LIMIT 5;
SELECT COUNT(*) as total_articles FROM articles;
```

## 📝 性能优化建议

1. **批量插入**: 项目已实现批量插入（每100条提交一次）
2. **索引优化**: 自动创建常用字段索引
3. **连接池**: 生产环境建议配置连接池
4. **分区表**: 大量数据时考虑按时间分区

## ⚠️ 注意事项

- SQLite 适合单进程，MySQL/PostgreSQL 支持多进程并发
- 首次运行会自动创建表和索引
- URL 字段有唯一约束，重复数据会被自动处理
- 建议在生产环境使用环境变量管理敏感信息