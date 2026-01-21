#!/usr/bin/env python3
"""
优化效果测试脚本
"""
import os
import sys
import time
import sqlite3
import subprocess
from pathlib import Path

def test_config_loading():
    """测试配置加载"""
    print("🧪 测试配置加载...")
    try:
        sys.path.insert(0, 'crawler')
        from config import config

        # 测试配置访问
        assert config.spider.name == "sina_kaifulee"
        assert config.spider.concurrent_requests == 16
        assert config.database.sqlite_batch_size == 100

        print("✅ 配置加载测试通过")
        return True
    except Exception as e:
        print(f"❌ 配置加载测试失败: {e}")
        return False

def test_validators():
    """测试数据验证器"""
    print("🧪 测试数据验证器...")
    try:
        from validators import DataValidator, validate_item

        validator = DataValidator()

        # 测试URL验证
        assert validator.validate_url("https://example.com") == True
        assert validator.validate_url("invalid-url") == False

        # 测试标题验证
        assert validator.validate_title("这是一个测试标题") == True
        assert validator.validate_title("404") == False

        print("✅ 数据验证器测试通过")
        return True
    except Exception as e:
        print(f"❌ 数据验证器测试失败: {e}")
        return False

def test_database_operations():
    """测试数据库操作"""
    print("🧪 测试数据库操作...")
    try:
        # 创建测试数据库
        test_db = "test_articles.db"
        conn = sqlite3.connect(test_db)
        cursor = conn.cursor()

        # 创建测试表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                url TEXT UNIQUE NOT NULL
            )
        """)

        # 插入测试数据
        cursor.execute(
            "INSERT INTO test_articles (title, url) VALUES (?, ?)",
            ("测试文章", "https://test.com/article/1")
        )

        conn.commit()
        conn.close()

        # 清理测试文件
        os.remove(test_db)

        print("✅ 数据库操作测试通过")
        return True
    except Exception as e:
        print(f"❌ 数据库操作测试失败: {e}")
        return False

def test_spider_import():
    """测试爬虫导入"""
    print("🧪 测试爬虫导入...")
    try:
        sys.path.insert(0, 'crawler')
        from spiders.sina_kaifulee import SinaKaifuLeeSpider

        # 测试爬虫类创建
        spider = SinaKaifuLeeSpider(max_items=10)
        assert spider.name == "sina_kaifulee"
        assert spider.max_items == 10

        print("✅ 爬虫导入测试通过")
        return True
    except Exception as e:
        print(f"❌ 爬虫导入测试失败: {e}")
        return False

def test_performance_monitoring():
    """测试性能监控"""
    print("🧪 测试性能监控...")
    try:
        from monitoring import SpiderMonitor

        # 创建监控器实例
        monitor = SpiderMonitor()
        assert hasattr(monitor, 'items_scraped')
        assert hasattr(monitor, 'responses_received')

        print("✅ 性能监控测试通过")
        return True
    except Exception as e:
        print(f"❌ 性能监控测试失败: {e}")
        return False

def run_quick_spider_test():
    """运行快速爬虫测试"""
    print("🧪 运行快速爬虫测试...")
    try:
        # 运行爬虫，限制为5篇文章进行���速测试
        cmd = [
            'scrapy', 'crawl', 'sina_kaifulee',
            '-a', 'max_items=5',
            '-a', 'max_pages=2',
            '-L', 'WARNING'  # 减少日志输出
        ]

        start_time = time.time()
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        elapsed = time.time() - start_time

        if result.returncode == 0:
            print(f"✅ 快速爬虫测试通过 (耗时: {elapsed:.2f}秒)")
            return True
        else:
            print(f"❌ 快速爬虫测试失败: {result.stderr}")
            return False

    except subprocess.TimeoutExpired:
        print("❌ 快速爬虫测试超时")
        return False
    except Exception as e:
        print(f"❌ 快速爬虫测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 50)
    print("🚀 开始优化效果测试")
    print("=" * 50)

    tests = [
        ("配置加载", test_config_loading),
        ("数据验证器", test_validators),
        ("数据库操作", test_database_operations),
        ("爬虫导入", test_spider_import),
        ("性能监控", test_performance_monitoring),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\n📋 {test_name}测试:")
        if test_func():
            passed += 1
        else:
            print(f"⚠️  {test_name}测试失败，继续其他测试...")

    # 可选的快速爬虫测试
    print(f"\n📋 快速爬虫测试 (可选):")
    print("⚠️  注意: 这将实际运行爬虫进行测试，可能需要几分钟时间")
    user_input = input("是否运行快速爬虫测试? (y/N): ").strip().lower()

    if user_input in ['y', 'yes']:
        if run_quick_spider_test():
            passed += 1
        total += 1

    # 输出测试结果
    print("\n" + "=" * 50)
    print(f"📊 测试结果: {passed}/{total} 通过")
    print("=" * 50)

    if passed == total:
        print("🎉 所有测试通过！优化效果良好。")
        return 0
    else:
        print("⚠️  部分测试失败，请检查优化配置。")
        return 1

if __name__ == '__main__':
    sys.exit(main())