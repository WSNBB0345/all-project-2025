# 数据采集实验：静态渲染网页抓取（Scrapy 项目）

本项目基于 Scrapy 实现对 **李开复的新浪博客**（http://blog.sina.com.cn/kaifulee） 的列表+详情静态抓取，满足实验要求：
- 抓取字段：标题、发表时间、正文内容、文章URL、标签、分类、阅读数、评论数、作者；
- 自动分页抓取，默认目标 **≥ 100 篇**；
- 数据持久化到 **CSV** 与 **SQLite**；
- 包含简单的数据清洗与去重逻辑；
- 提供评分点位说明与运行教程。

## 1. 环境准备
```bash
conda create -n crawl python=3.10 -y
conda activate crawl
pip install -r requirements.txt
```

## 2. 运行方式

### 基本运行（默认SQLite数据库）
```bash
# 仅存储到数据库（默认 SQLite，目标 120 篇）
scrapy crawl sina_kaifulee

# 同时输出 CSV 和数据库
scrapy crawl sina_kaifulee -O output/articles.csv

# 指定最大抓取量（如 150 篇）
scrapy crawl sina_kaifulee -a max_items=150
```

### 数据库选项
项目支持多种数据库，详见 `database_setup.md`：
- **SQLite**（默认）：`output/articles.db`
- **MySQL**：需配置连接参数
- **PostgreSQL**：需配置连接参数

> 💡 **新功能**：优化的数据库管道支持批量插入、自动重试和更好的错误处理。

## 3. 评分点位对照
- 字段抓取（满分 35 分）
  - 标题、时间、正文、URL、作者（5×5=25 分）
  - 额外字段：标签、分类、阅读数、评论数（取其二给满分）
- 自动抓取 ≥100 篇（满分 25 分）
- 数据持久化（满分 20 分）
  - CSV 10 分 + SQLite 20 分（取高分项）
- 数据处理（满分 15 分）
  - 示例处理：HTML 去噪、时间归一化、正文合并、去重、空字段兜底
- 报告格式（5 分）
  - 可直接将 `docs/实验报告模板.md` 复制到你的报告中完善

## 4. 目录结构
```
data_collect_lab/
├─ README.md
├─ requirements.txt
├─ scrapy.cfg
├─ docs/
│  └─ 实验报告模板.md
└─ crawler/
   ├─ __init__.py
   ├─ items.py
   ├─ middlewares.py
   ├─ pipelines.py
   ├─ settings.py
   └─ spiders/
      ├─ __init__.py
      └─ sina_kaifulee.py
```

## 5. 注意事项
- 仅抓取 **静态渲染** 的页面内容；不进行登录/自动化/JS渲染；
- 合理设置并发、下载延迟，遵守站点规则；
- 如页面结构改版，可在 `spiders/sina_kaifulee.py` 中微调 XPath/CSS 选择器或正则；
- 如果你想改成抓取 **人民网滚动新闻** 或 **腾讯公益**，保留整体框架，只需更换 `start_urls` 与解析函数即可。
