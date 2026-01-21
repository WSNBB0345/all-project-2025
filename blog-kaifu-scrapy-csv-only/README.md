# blog-kaifu-scrapy (CSV-only)

一个只将抓取结果写入 CSV 的 Scrapy 工程，用于抓取“李开复的博客”文章与动态统计数据（如阅读/评论/点赞/收藏数）。本项目目标是简单、可复现地导出能在 Excel 中直接打开的 UTF-8（带 BOM）CSV 文件。

## 目录结构概览

主要文件/目录：

- `kaifu.csv` — 运行爬虫后在工程根目录生成的输出文件（默认 CSV，UTF-8 with BOM）。
- `requirements.txt` — Python 依赖列表。
- `scrapy.cfg` — Scrapy 项目配置入口。
- `blog/` — Scrapy 项目包，包含爬虫代码与配置：
	- `items.py` — 数据模型（CSV 的列定义）。
	- `spiders/kaifu.py` — 实际爬虫实现。
	- `pipelines.py` — 可选的数据清洗/持久化逻辑。
	- `settings.py` — Scrapy 设置（建议在此或命令行设置输出编码）。

## 先决条件

- 推荐使用 Python 3.8+（任一 3.x 版本通常可用，但建议 3.8 或更高以获得更好兼容性）。
- 建议使用虚拟环境以避免污染全局环境。

## 安装依赖

在工程根目录下：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

（如果你使用 cmd 或 bash，激活虚拟环境的命令会有所不同。）

## 运行爬虫

最简单的运行方式（项目默认配置）：

```powershell
scrapy crawl kaifu
```

上面的命令会按照项目内设置运行爬虫，并在项目根目录生成 `kaifu.csv`（如果项目使用了 Scrapy 的 Feed Exporter 或 pipeline 进行写入）。

建议显式指定输出文件和编码，以保证 CSV 带 BOM（便于 Windows 下 Excel 正确显示中文）：

```powershell
scrapy crawl kaifu -o kaifu.csv -t csv -s FEED_EXPORT_ENCODING=utf-8-sig
```

说明：`-s FEED_EXPORT_ENCODING=utf-8-sig` 会让 Scrapy 使用带 BOM 的 UTF-8 输出（Excel 友好）。如果项目使用自定义 pipeline 写入文件，也请确保 pipeline 使用 `utf-8-sig` 或显式写入 BOM (`\ufeff`)。

## 输出说明

- 文件：`kaifu.csv`（位于项目根目录）
- 编码：UTF-8 with BOM（utf-8-sig）
- 列/字段：与 `blog/items.py` 中定义的字段一致（通常包含文章标题、URL、发布时间、阅读数、评论数、点赞数、收藏数等）。

如果运行后没有生成 `kaifu.csv`，请检查日志中的错误或确认 `ITEM_PIPELINES` / Feed Exporter 配置是否正确。

## 常见问题 & 故障排查

- 中文乱码：确保使用 `-s FEED_EXPORT_ENCODING=utf-8-sig` 或在 `settings.py` 中设置 `FEED_EXPORT_ENCODING = 'utf-8-sig'`，或在 pipeline 中写入 BOM。
- 动态统计缺失：部分统计数据可能通过前端 JS 异步加载（API），需要在 `spiders/kaifu.py` 中额外请求相应 API 接口；若未实现，CSV 可能只包含静态可见内容。
- 请求失败/被限速：请适当降低并发、增加 `DOWNLOAD_DELAY`，并遵守目标站点的 robots 规则（可通过 `ROBOTSTXT_OBEY` 设置）。

## 开发与测试

- 如果你要修改爬虫逻辑，推荐先在一个小范围（1-2 个页面）本地测试解析函数，再整体运行。
- 可添加简单的集成测试或使用 `responses` / 请求 mock 来断言解析结果。

## 建议的微改进（非必须，但推荐）

1. 在 `settings.py` 中设置 `FEED_EXPORT_ENCODING = 'utf-8-sig'` 以避免每次命令行都传参。
2. 添加 `.gitignore`，忽略 `kaifu.csv`、虚拟环境目录（如 `.venv/`）和 `__pycache__/`。
3. 在 `requirements.txt` 中固定关键依赖版本（例如 `Scrapy==2.8.0`），便于复现环境。
4. 如需长期运行或 CI，可封装为 Docker 镜像以保证环境一致性。

## 贡献

欢迎提交 Issue 或 PR。请在 PR 中包含：修改目的、简要说明与必要的测试/运行说明。

## 许可证

本仓库未在此声明特定许可证。若准备公开共享代码，请在仓库根目录添加 `LICENSE` 文件并在 README 中声明许可类型。

---

如果你希望我同时：

- 在 `blog/settings.py` 中添加 `FEED_EXPORT_ENCODING = 'utf-8-sig'`（推荐），或
- 添加一个简单的 `.gitignore`，或
- 把 `requirements.txt` 固定版本（我可以帮你更新），

告诉我你希望我接着做哪个，我会继续操作并做小的验证。
