# IP Tracker 项目结构

## 项目概览
专业的IP地址追踪和分类工具，支持自动浏览器集成和威胁情报分析。

## 目录结构

```
ip-tracker/
├── .env.example              # 环境变量示例文件
├── .gitignore               # Git忽略文件配置
├── Makefile                 # 构建和开发脚本
├── pyproject.toml           # Python项目配置文件
├── README.md                # 项目说明文档
├── requirements.txt         # 依赖包列表
├── setup.py                 # 项目安装脚本
│
├── src/                     # 核心源代码
│   ├── __init__.py         # 包初始化文件
│   ├── main.py             # 主程序入口
│   └── ip_tracker.py       # IP追踪核心模块
│
├── utils/                   # 工具模块
│   └── db_manager.py       # 数据库管理工具
│
├── scripts/                 # 脚本文件
│   ├── db_shell.py         # 数据库交互式Shell
│   └── db_stats.py         # 数据库统计查看器
│
├── config/                  # 配置文件
│   └── config.py           # 项目配置
│
├── tests/                   # 测试文件
│   └── test_tracker.py     # 核心功能测试
│
├── data/                    # 数据目录
│   └── ip_database.db      # 本地SQLite数据库
│
├── logs/                    # 日志目录
│   └── (运行时生成)         # 程序运行日志
│
├── reports/                 # 报告输出目录
│   └── (运行时生成)         # IP追踪报告
│
└── docs/                    # 文档目录
    └── PROJECT_STRUCTURE.md # 本文件
```

## 核心文件说明

### 主要模块
- **src/main.py**: 主程序入口，处理用户交互和命令解析
- **src/ip_tracker.py**: IP追踪核心功能，包括地理位置查询、威胁检测、端口扫描等
- **utils/db_manager.py**: 数据库管理工具，提供数据存储、查询和统计功能

### 配置文件
- **pyproject.toml**: 现代Python项目配置，包含依赖、构建配置等
- **requirements.txt**: 基本依赖包列表
- **config/config.py**: 项目运行时配置
- **.env.example**: 环境变量配置模板

### 工具脚本
- **Makefile**: 提供便捷的开发和部署命令
- **scripts/db_shell.py**: 交互式数据库管理工具
- **scripts/db_stats.py**: 数据库统计信息查看器

### ��试
- **tests/test_tracker.py**: 核心功能的单元测试和集成测试

## 运行时生成的文件

### 数据存储
- **data/ip_database.db**: SQLite数据库，存储IP信息和缓存数据

### 输出文件
- **reports/**: IP追踪分析报告输出目录
- **logs/**: 程序运行日志目录

## 项目特点

### 功能特性
1. **多源IP提取**: 从URL自动提取相关IP地址
2. **地理位置分析**: 整合多个地理位置API
3. **威胁情报检测**: 恶意IP、VPN、Tor节点识别
4. **网络服务识别**: 端口扫描和技术栈识别
5. **自动浏览器集成**: 自动打开网站和地图查看
6. **本地数据缓存**: SQLite数据库存储，支持大规模数据
7. **交互式Shell**: 强大的数据库查询和管理工具

### 技术栈
- **语言**: Python 3.7+
- **数据库**: SQLite
- **网络请求**: requests
- **域名解析**: python-whois
- **地理信息**: geoip2
- **并发处理**: ThreadPoolExecutor

## 清理记录

### 已删除的临时文件
- `test_fix.py` - 临时测试文件
- `test_fix_ascii.py` - 临时测试文件
- `test_minimal.py` - 临时测试文件
- `auto_browser_demo.py` - 临时演示文件
- `auto_browser_ascii.py` - 临时演示文件
- `src/main_windows.py` - Windows特定版本（已整合）
- `scripts/db_shell_windows.py` - Windows特定脚本（已整合）
- `ip_database.db` - 根目录重复的数据库文件

### 新增的配置文件
- `.gitignore` - Git版本控制忽略文件配置

### 项目规模
- **清理前**: ~400K+ (包含大量临时文件)
- **清理后**: ~261K (仅保留核心文件)
- **减少**: ~35% 的文件大小

## 开发指南

### 环境设置
```bash
# 安装依赖
pip install -r requirements.txt

# 开发模式安装
pip install -e .

# 初始化数据库
make init-db
```

### 运行方式
```bash
# 主程序
python src/main.py

# 数据库Shell
python scripts/db_shell.py

# 数据库统计
python scripts/db_stats.py

# 使用Makefile
make run
make db-shell
```

### 测试
```bash
# 运行测试
make test

# 代码检查
make lint

# 代码格式化
make format
```

## 维护说明

1. **定期清理**: 定期清理 reports/ 目录中的旧报告文件
2. **数据库维护**: 定期备份数据库文件
3. **依赖更新**: 定期更新依赖包版本
4. **日志监控**: 监控 logs/ 目录中的日志文件大小