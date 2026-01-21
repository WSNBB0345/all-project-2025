# blog-kaifu-scrapy

抓取“李开复的博客”文章数据的 Scrapy 工程。包含：列表页抓取、详情页解析、Ajax 动态数据（阅读/评论/点赞/收藏数）获取、CSV 与 MySQL 双通道持久化。

## 目录结构
```
blog-kaifu-scrapy/
├── scrapy.cfg
└── blog/
    ├── __init__.py
    ├── items.py
    ├── pipelines.py
    ├── settings.py
    └── spiders/
        ├── __init__.py
        └── kaifu.py
```

## 环境准备
```bash
# Python >= 3.9 建议
pip install -r requirements.txt
# 或者分别安装
# pip install Scrapy PyMySQL
```

## MySQL 初始化
```sql
CREATE DATABASE IF NOT EXISTS kaifu CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE kaifu;
-- 可不手工建表，运行时管道会自动建表（若不存在）。
```

> 推荐将数据库密码以环境变量注入：
```bash
export DB_PASSWORD='你的密码'
```

如需修改数据库连接，编辑 `blog/settings.py` 中的 `MYSQL_*` 配置。

## 运行
```bash
# 方式一：在工程根目录
scrapy crawl kaifu

# 方式二：指定日志等级（默认 WARNING）
scrapy crawl kaifu -s LOG_LEVEL=INFO
```

## 输出
- CSV：工程根目录生成 `kaifu.csv`
- MySQL：库 `kaifu`，表 `kaifu_table`

## 注意
- 项目设定 `CLOSESPIDER_ITEMCOUNT = 120`，爬满 120 条后自动停止；按需在 `blog/settings.py` 中调整。
- 若目标站点限流，适当增大 `DOWNLOAD_DELAY` 或启用 AutoThrottle。
