# IP追踪工具 Makefile
# IP Tracker Tool Makefile

.PHONY: help install dev-install test clean run docs format lint

# 默认目标
help:
	@echo "IP追踪工具 - 可用命令:"
	@echo ""
	@echo "📦 安装:"
	@echo "  install     - 安装生产环境依赖"
	@echo "  dev-install - 安装开发环境依赖"
	@echo ""
	@echo "🚀 运行:"
	@echo "  run         - 运行主程序"
	@echo "  db-shell    - 打开数据库交互式Shell"
	@echo "  test        - 运行测试"
	@echo ""
	@echo "🔧 开发:"
	@echo "  format      - 格式化代码"
	@echo "  lint        - 代码检查"
	@echo "  docs        - 生成文档"
	@echo ""
	@echo "🧹 清理:"
	@echo "  clean       - 清理临时文件和缓存"
	@echo ""

# 安装
install:
	@echo "📦 安装生产环境依赖..."
	python -m pip install -r requirements.txt
	python -m pip install -e .

dev-install:
	@echo "📦 安装开发环境依赖..."
	python -m pip install -r requirements.txt
	python -m pip install -e ".[dev]"
	cp .env.example .env

# 运行
run:
	@echo "🚀 启动IP追踪工具..."
	python src/main.py

db-shell:
	@echo "🗄️  打开数据库交互式Shell..."
	python scripts/db_shell.py

test:
	@echo "🧪 运行测试..."
	python -m pytest tests/ -v --cov=src --cov-report=html --cov-report=term-missing

# 开发工具
format:
	@echo "🎨 格式化代码..."
	black src/ utils/ tests/ scripts/
	isort src/ utils/ tests/ scripts/

lint:
	@echo "🔍 代码检查..."
	flake8 src/ utils/ tests/ scripts/
	mypy src/

docs:
	@echo "📚 生成文档..."
	@echo "文档生成功能待实现"

# 清理
clean:
	@echo "🧹 清理临时文件..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .coverage htmlcov/
	rm -rf .pytest_cache/

# 数据库管理
init-db:
	@echo "🗄️  初始化数据库..."
	mkdir -p data logs reports
	python -c "from utils.db_manager import DatabaseManager; DatabaseManager()"

backup-db:
	@echo "💾 备份数据库..."
	mkdir -p data/backups
	@if [ -f data/ip_database.db ]; then \
		cp data/ip_database.db data/backups/ip_database_$(shell date +%Y%m%d_%H%M%S).db; \
		echo "✅ 数据库已备份"; \
	else \
		echo "❌ 数据库文件不存在"; \
	fi

# 开发服务器
dev:
	@echo "🔧 开发模式..."
	DEBUG=True python src/main.py

# 生产部署
build:
	@echo "🏗️  构建项目..."
	python -m build

publish:
	@echo "📤 发布到PyPI..."
	python -m twine upload dist/*

# 快速开始
quickstart: dev-install init-db run

# 完整安装
full-install: dev-install test run