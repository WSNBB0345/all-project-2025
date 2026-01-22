# 大三上 项目合集

本目录汇总了大三上阶段的课程实验与项目代码。请进入各子目录查看对应 README 获取详细说明与运行方式。

## 通用说明
- 大部分项目为 Python 工程，依赖见各目录的 `requirements.txt`。
- 需要数据集的项目会在各自 README 中说明下载与放置位置。
- 运行示例仅供参考，按子项目 README 为准。

## 项目一览
- [blog-kaifu-scrapy](./blog-kaifu-scrapy): Scrapy 抓取李开复博客，CSV + MySQL 双通道持久化。
- [blog-kaifu-scrapy-csv-only](./blog-kaifu-scrapy-csv-only): Scrapy 抓取李开复博客，仅导出 CSV。
- [cnn](./cnn): DCGAN CIFAR-10（PyTorch），运行 `python train_gan.py` 训练。
- [cnn_cifar10_viz_ready](./cnn_cifar10_viz_ready): CIFAR-10 CNN 训练与可视化，运行 `python main.py`。
- [code](./code): TextCNN 情感分类（ChnSentiCorp），运行 `python -m src.train`。
- [data_collect_lab](./data_collect_lab): 数据采集实验（Scrapy 静态抓取 + CSV/SQLite）。
- [financial_risk_project](./financial_risk_project): 金融风险预测（天池 531830），需手动下载数据后训练/预测。
- [kmeans_cluster_project](./kmeans_cluster_project): K-Means 聚类实验，运行 `python -m src.main`。
- [mnt](./mnt): Diabetes Classification，多分类器对比，运行 `python src/comparison_classifiers.py`。
- [project_leaderboard](./project_leaderboard): Flask + Redis 排行榜示例，运行 `python app.py`（需 Redis）。
- [mock](./mock): 示例数据（orders.bson / metadata）。

### 人工智能
- [人工智能/eight_puzzle](./人工智能/eight_puzzle): 8 数码问题求解，运行 `python main.py --algo astar` 等。
- [人工智能/imdb_lstm_complete_project](./人工智能/imdb_lstm_complete_project): IMDb LSTM 情感分类，运行 `python main.py train/evaluate`。
- [人工智能/tc_handwriting_project](./人工智能/tc_handwriting_project): 繁体中文手写体识别，运行 `python src/train.py`。

### 机器学习实验
- [机器学习实验/实验1](./机器学习实验/实验1): Abalone 回归实验，运行 `python src/main.py`。
- [机器学习实验/实验4](./机器学习实验/实验4): Apriori 关联规则实验，运行 `python main.py`。

### 其他
- [第二个神奇的项目](./第二个神奇的项目): IP 追踪分类工具，运行 `python src/main.py`。
- [大傻子一号](./大傻子一号): IP 追踪分类工具（同上）。
- [大傻子一号 - 副本](./大傻子一号%20-%20副本): IP 追踪分类工具（备份副本）。
