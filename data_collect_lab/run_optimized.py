#!/usr/bin/env python3
"""
优化后的爬虫运行脚本
提供更好的用户体验和监控功能
"""
import os
import sys
import argparse
import subprocess
import time
from pathlib import Path

def check_environment():
    """检查运行环境"""
    print("🔍 检查运行环境...")

    # 检查Python版本
    if sys.version_info < (3, 8):
        print("❌ 需要Python 3.8或更高版本")
        return False

    # 检查依赖
    required_packages = ['scrapy', 'beautifulsoup4', 'lxml', 'python-dateutil']
    missing_packages = []

    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)

    if missing_packages:
        print(f"❌ 缺少依赖包: {', '.join(missing_packages)}")
        print("💡 运行: pip install -r requirements.txt")
        return False

    print("✅ 环境检查通过")
    return True

def validate_args(args):
    """验证参数"""
    if args.max_items and args.max_items <= 0:
        print("❌ max_items必须大于0")
        return False

    if args.max_pages and args.max_pages <= 0:
        print("❌ max_pages必须大于0")
        return False

    return True

def run_spider(args):
    """运行爬虫"""
    # 构建scrapy命令
    cmd = [
        'scrapy', 'crawl', 'sina_kaifulee',
        '-L', args.log_level
    ]

    # 添加参数
    if args.max_items:
        cmd.extend(['-a', f'max_items={args.max_items}'])

    if args.max_pages:
        cmd.extend(['-a', f'max_pages={args.max_pages}'])

    # 添加输出文件
    if args.output:
        cmd.extend(['-O', args.output])

    print(f"🚀 启动爬虫: {' '.join(cmd)}")
    print(f"📊 目标: {args.max_items or '默认'} 篇文章")
    print(f"📁 输出: {args.output or '数据库'}")
    print("=" * 50)

    # 运行爬虫
    start_time = time.time()

    try:
        process = subprocess.run(cmd, check=True)
        elapsed = time.time() - start_time

        print("=" * 50)
        print(f"✅ 爬虫完成，耗时: {elapsed:.2f}秒")

        # 显示结果统计
        show_results(args)

    except subprocess.CalledProcessError as e:
        print(f"❌ 爬虫运行失败: {e}")
        return False
    except KeyboardInterrupt:
        print("\n⏹️  用户中断爬虫")
        return False

    return True

def show_results(args):
    """显示结果统计"""
    output_dir = Path("output")

    # 统计数据库记录
    if output_dir.exists():
        try:
            import sqlite3
            db_path = output_dir / "articles.db"
            if db_path.exists():
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM articles")
                count = cursor.fetchone()[0]
                conn.close()
                print(f"📈 数据库中共有 {count} 条记录")
        except Exception as e:
            print(f"⚠️  无法读取数据库统计: {e}")

    # 显示输出文件信息
    if args.output and Path(args.output).exists():
        file_size = Path(args.output).stat().st_size / 1024 / 1024
        print(f"📄 输出文件: {args.output} ({file_size:.2f} MB)")

def main():
    parser = argparse.ArgumentParser(
        description="优化后的新浪博客爬虫",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python run_optimized.py                    # 使用默认设置
  python run_optimized.py -o output.csv     # 输出到CSV文件
  python run_optimized.py -m 50 -p 10       # 抓取50篇文章，最多10页
  python run_optimized.py -l DEBUG          # 启用调试日志
        """
    )

    parser.add_argument('-m', '--max-items', type=int,
                       help='最大抓取文章数量 (默认: 120)')
    parser.add_argument('-p', '--max-pages', type=int,
                       help='最大抓取页数 (默认: 200)')
    parser.add_argument('-o', '--output', type=str,
                       help='输出文件路径 (如: output/articles.csv)')
    parser.add_argument('-l', '--log-level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       default='INFO', help='日志级别 (默认: INFO)')
    parser.add_argument('--check-only', action='store_true',
                       help='仅检查环境，不运行爬虫')

    args = parser.parse_args()

    # 检查环境
    if not check_environment():
        sys.exit(1)

    if args.check_only:
        print("✅ 环境检查完成，可以运行爬虫")
        return

    # 验证参数
    if not validate_args(args):
        sys.exit(1)

    # 运行爬虫
    if not run_spider(args):
        sys.exit(1)

if __name__ == '__main__':
    main()