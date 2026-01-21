# IP追踪分类工具

[![Python Version](https://img.shields.io/badge/python-3.7+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)]()

专业的IP地址追踪和威胁分析工具，集成自动浏览器搜索功能，专为安全研究和威胁情报收集设计。

## ✨ 核心功能

- **🌐 智能IP追踪** - 从URL提取IP、子域名解析、智能缓存
- **🚀 自动浏览器搜索** - 多引擎搜索、威胁分析、批量标签页管理
- **📍 地理位置分析** - 多源API查询、AS号码追踪、在线地图集成
- **🔒 威胁情报分析** - 恶意IP检测、声誉评分、威胁等级分类
- **🛡️ 网络服务识别** - 端口扫描、技术栈识别、实时检测
- **📊 数据管理** - SQLite数据库、交互式Shell、数据导出
- **🌐 浏览器集成** - 自动打开网站、地图查看、可视化选项

## 🚀 快速开始

### 环境要求
- Python 3.7+
- 网络连接

### 安装运行
```bash
# 克隆项目
git clone <repository-url>
cd ip-tracker

# 快速启动
python src/main.py

# 或使用数据库工具
python scripts/db_shell.py
```

### Docker运行
```bash
docker build -t ip-tracker .
docker run -it -v $(pwd)/data:/app/data ip-tracker
```

## 📖 使用指南

### 基本命令
```bash
# 启动工具
python src/main.py

# 追踪IP或网站
> 8.8.8.8
> https://google.com

# 增强分析（推荐）
> enhanced https://github.com

# 仅浏览器搜索
> browse-search 8.8.8.8

# 自动打开网站
> auto https://example.com
```

### 数据库管理
```bash
# 数据库Shell
python scripts/db_shell.py



# 统计信息
python scripts/db_stats.py

# 命令行工具
python -m utils.db_manager stats
python -m utils.db_manager search --country US
python -m utils.db_manager export data.jsonn
```

## 📊 输出示例

### IP追踪报告
```
IP追踪分析报告
============================================================
目标: https://google.com
发现IP: 142.250.187.78 (google.com)
位置: Mountain View, California, US
ISP: Google LLC
AS: AS15169 - GOOGLE
威胁等级: low (85/100)
开放端口: 80, 443
技术: GWS, HTTPS
```

## 🏗️ 项目结构

```
ip-tracker/
├── src/                     # 核心源代码
├── utils/                   # 工具模块
├── scripts/                 # 脚本文件
├── config/                  # 配置文件
├── data/                    # 数据目录
├── tests/                   # 测试文件
├── docs/                    # 文档目录
└── requirements.txt         # 依赖包
```

## ⚙️ 配置说明

### 环境变量
复制 `.env.example` 为 `.env`：
```bash
VIRUSTOTAL_API_KEY=your_api_key
ABUSEIPDB_API_KEY=your_api_key
DATABASE_PATH=data/ip_database.db
```

## 🔧 技术栈

- **核心语言**: Python 3.7+
- **数据库**: SQLite
- **并发处理**: ThreadPoolExecutor
- **API集成**: ip-api.com, ipinfo.io, VirusTotal
- **跨平台**: Windows, Linux, macOS

## 🐛 故障排除

### 常见问题
1. **编码问题**: 使用 `python src/main.py` 直接运行
2. **数据库错误**: 删除 `data/ip_database.db` 重新创建
3. **API超时**: 检查网络连接，调整配置文件

### 获取帮助
```bash
# 查看帮助
python src/main.py help

# 调试模式
python src/main.py --debug
```

## 🔒 安全说明

✅ **合法用途**:
- 网络安全研究
- 威胁情报收集
- 安全审计分析

❌ **禁止用途**:
- 非法入侵攻击
- 恶意追踪监控
- 侵犯他人隐私

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 📞 支持

- 🐛 问题反馈: [GitHub Issues](https://github.com/your-repo/ip-tracker/issues)
- 📖 文档: [项目Wiki](https://github.com/your-repo/ip-tracker/wiki)

---

**免责声明**: 本工具仅供学习和合法安全研究使用。使用者需遵守当地法律法规。
