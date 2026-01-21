#!/usr/bin/env python3
"""
IP追踪分类工具 - 主程序入口
IP Tracking and Classification Tool - Main Entry Point
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# 导入核心模块
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'tests', 'src'))
from ip_tracker import IPT_tracker
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'utils'))
from db_manager import DatabaseManager
import webbrowser
import time
from datetime import datetime

def open_url_in_browser(url: str):
    """在浏览器中打开URL"""
    try:
        print(f"[BROWSER] Opening: {url}")
        webbrowser.open(url)
        time.sleep(2)
    except Exception as e:
        print(f"[ERROR] Cannot open browser: {e}")

def auto_search_browser(target: str, ip_list=None):
    """自动在浏览器中搜索目标"""
    import urllib.parse

    # 搜索引擎URL列表
    search_engines = [
        "https://www.google.com/search?q=",
        "https://www.bing.com/search?q=",
        "https://duckduckgo.com/?q=",
        "https://www.baidu.com/s?wd="
    ]

    print(f"\n[AUTO SEARCH] Starting automated browser search for: {target}")
    print("=" * 60)

    # 1. 搜索原始URL/IP
    search_term = urllib.parse.quote(target)
    for i, engine in enumerate(search_engines):
        search_url = engine + search_term
        print(f"[SEARCH {i+1}] Searching in {engine.split('/')[2]}...")
        open_url_in_browser(search_url)
        time.sleep(1)

    # 2. 如果有IP列表，搜索每个IP
    if ip_list:
        for ip in ip_list[:3]:  # 限制搜索前3个IP避免过多
            print(f"\n[IP SEARCH] Searching for IP: {ip}")
            # 搜索IP相关信息
            ip_search_terms = [
                ip,
                f"whois {ip}",
                f"location {ip}",
                f"threat {ip}",
                f"reputation {ip}"
            ]

            for term in ip_search_terms:
                encoded_term = urllib.parse.quote(term)
                search_url = search_engines[0] + encoded_term  # 使用Google搜索
                print(f"[SEARCH] Searching: {term}")
                open_url_in_browser(search_url)
                time.sleep(1)

    # 3. 安全搜索
    security_search_terms = [
        f"{target} security analysis",
        f"{target} malware check",
        f"{target} virus total",
        f"{target} reputation"
    ]

    print(f"\n[SECURITY SEARCH] Performing security analysis searches...")
    for term in security_search_terms:
        encoded_term = urllib.parse.quote(term)
        search_url = search_engines[0] + encoded_term
        print(f"[SECURITY] Searching: {term}")
        open_url_in_browser(search_url)
        time.sleep(1)

    print(f"\n[AUTO SEARCH] Completed automated search process")
    print(f"[INFO] Multiple browser tabs should now be open with search results")
    print(f"[INFO] Please review the search results for security analysis")

def enhanced_url_analysis(url: str):
    """增强的URL分析，包含自动浏览器搜索"""
    tracker = IPT_tracker()

    print(f"\n[ENHANCED ANALYSIS] Starting comprehensive analysis of: {url}")
    print("=" * 60)

    # 1. 基础IP追踪
    print(f"\n[STEP 1] Performing IP tracking...")
    result = tracker.track_url(url)

    if result and result['ip_details']:
        ip_list = list(result['ip_details'].keys())
        print(f"[SUCCESS] Found {len(ip_list)} IP addresses: {', '.join(ip_list)}")

        # 2. 生成详细报告
        print(f"\n[STEP 2] Generating detailed report...")
        report = tracker.generate_report(result)
        print(report)

        # 3. 自动浏览器搜索
        print(f"\n[STEP 3] Starting automated browser search...")
        auto_search_browser(url, ip_list)

        # 4. 打开原始网站
        print(f"\n[STEP 4] Opening original website...")
        open_url_in_browser(url)

        return result
    else:
        print(f"[ERROR] Failed to track URL: {url}")
        return None

def show_help():
    """显示帮助信息"""
    help_text = """
[HELP] IP Tracker Commands Guide

[BASIC COMMANDS]
  * IP Address          - Track single IP address
    Example: 8.8.8.8

  * URL                 - Track all IPs of a website
    Example: https://example.com

  * auto URL           - Auto open browser and track
    Example: auto https://google.com

[ENHANCED COMMANDS]
  * enhanced URL       - Comprehensive analysis with auto browser search
    Example: enhanced https://google.com
    [Features: IP tracking + security analysis + multi-engine search]

  * browse-search TARGET - Browser-only search mode
    Example: browse-search 8.8.8.8
    [Features: Searches target across multiple search engines]

[DATABASE COMMANDS]
  * stats              - Show database statistics
  * search <criteria>  - Search database
    Example: search --country US --limit 10

[FEATURES]
  * Auto browser opening with multiple search engines
  * Security analysis searches (malware, threat, reputation)
  * IP geolocation and WHOIS searches
  * Multi-engine web searches (Google, Bing, DuckDuckGo, Baidu)
  * Automated threat intelligence gathering

[TIPS]
  * Use 'quit' or 'exit' to exit program
  * Supports IPv4 and IPv6 addresses
  * Auto-saves reports to reports/ directory
  * Database cache for 7 days to avoid duplicate queries
  * Enhanced mode opens 10+ browser tabs automatically
    """
    print(help_text)

def show_database_stats():
    """显示数据库统计信息"""
    try:
        db_manager = DatabaseManager()
        stats = db_manager.get_statistics()

        print("Database Statistics")
        print("=" * 50)
        print(f"Total IPs: {stats.get('total_ips', 0)}")

        if stats.get('last_update'):
            print(f"Last update: {stats['last_update']}")

        print("\nTop Countries (Top 5):")
        for country, count in stats.get('country_stats', [])[:5]:
            print(f"  {country}: {count}")

        print("\nThreat Level Distribution:")
        for level, count in stats.get('threat_stats', []):
            print(f"  {level}: {count}")

        print("\nTop ISPs (Top 5):")
        for isp, count in stats.get('isp_stats', [])[:5]:
            print(f"  {isp[:30]}...: {count}")

    except Exception as e:
        print(f"[ERROR] Failed to get statistics: {e}")

def search_database(query: str):
    """搜索数据库"""
    try:
        db_manager = DatabaseManager()

        # 简单解析搜索参数
        args = query.split()
        params = {}

        i = 0
        while i < len(args):
            if args[i] == '--country' and i + 1 < len(args):
                params['country'] = args[i + 1]
                i += 2
            elif args[i] == '--threat' and i + 1 < len(args):
                params['threat_level'] = args[i + 1]
                i += 2
            elif args[i] == '--isp' and i + 1 < len(args):
                params['isp'] = args[i + 1]
                i += 2
            elif args[i] == '--limit' and i + 1 < len(args):
                params['limit'] = int(args[i + 1])
                i += 2
            else:
                i += 1

        results = db_manager.search_ips(**params)

        if results:
            print(f"[FOUND] {len(results)} results:")
            print("-" * 100)
            for result in results:
                print(f"IP: {result['ip']} | {result.get('hostname', '')}")
                print(f"Location: {result.get('city', '')}, {result.get('country', '')} ({result.get('country_code', '')})")
                print(f"ISP: {result.get('isp', '')}")
                print(f"Threat Level: {result.get('threat_level', '')} | Reputation: {result.get('reputation_score', '')}")
                print(f"Last Updated: {result.get('last_seen', '')}")
                print("-" * 100)
        else:
            print("[INFO] No matching results found")

    except Exception as e:
        print(f"[ERROR] Search failed: {e}")

def save_report(report: str):
    """保存报告到文件"""
    try:
        # 确保报告目录存在
        reports_dir = PROJECT_ROOT / 'reports'
        reports_dir.mkdir(exist_ok=True)

        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = reports_dir / f"ip_tracking_report_{timestamp}.txt"

        # 保存报告
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)

        print(f"[SUCCESS] Report saved to: {filename}")

    except Exception as e:
        print(f"[ERROR] Failed to save report: {e}")

def offer_map_view(result):
    """提供地图查看选项"""
    try:
        if not result.get('ip_details'):
            return

        print("\nOnline Map Links:")
        map_links = []

        for ip in list(result['ips_found'])[:3]:  # Show first 3 IPs
            map_url = f"https://www.iplocation.org/ip-lookup/{ip}"
            map_links.append(map_url)
            print(f"  {ip}: {map_url}")

        if map_links:
            map_choice = input("\nOpen IP location maps in browser? (y/n): ").strip().lower()
            if map_choice in ['y', 'yes']:
                for map_url in map_links:
                    webbrowser.open(map_url)
                    time.sleep(1)

    except Exception as e:
        print(f"[ERROR] Map function error: {e}")

def main():
    """主函数"""
    print("=== IP Tracker v1.0.0 ===")
    print("Advanced IP Address Tracking and Analysis Tool")
    print("Type 'help' for commands guide")
    print("Type 'quit' to exit program\n")

    tracker = IPT_tracker()

    while True:
        try:
            user_input = input("Enter command: ").strip()

            if user_input.lower() in ['quit', 'exit', 'q']:
                print("Thank you for using IP Tracker!")
                break

            if user_input.lower() == 'help':
                show_help()
                continue

            if user_input.lower() == 'stats':
                show_database_stats()
                continue

            if user_input.lower().startswith('search '):
                search_database(user_input[7:])
                continue

            if user_input.lower().startswith('enhanced '):
                # 增强分析模式 - 包含自动浏览器搜索
                target = user_input[10:].strip()
                if target.startswith(('http://', 'https://')):
                    enhanced_url_analysis(target)
                else:
                    print(f"[ERROR] Enhanced analysis requires a URL (starting with http:// or https://)")
                continue

            if user_input.lower().startswith('browse-search '):
                # 仅浏览器搜索模式
                target = user_input[14:].strip()
                if target:
                    auto_search_browser(target)
                else:
                    print(f"[ERROR] Please provide a target to search")
                continue

            # 检查是否需要自动打开浏览器
            auto_open = False
            target = user_input

            if user_input.lower().startswith('auto '):
                auto_open = True
                target = user_input[5:].strip()

            if not target:
                continue

            print(f"\nStarting tracking: {target}")
            print("-" * 50)

            try:
                # 如果是URL且需要自动打开浏览器
                if auto_open and target.startswith(('http://', 'https://')):
                    open_url_in_browser(target)

                # 执行追踪
                if target.startswith(('http://', 'https://')):
                    result = tracker.track_url(target)
                else:
                    ip_info = tracker.track_ip(target)
                    result = {
                        'url': target,
                        'ips_found': [target],
                        'ip_details': {target: ip_info},
                        'timestamp': datetime.now().isoformat()
                    }

                # 生成并显示报告
                report = tracker.generate_report(result)
                print(report)

                # 保存报告
                save_report(report)

                # 询问是否查看地图
                offer_map_view(result)

            except Exception as e:
                print(f"[ERROR] Tracking failed: {e}")
                if "--debug" in sys.argv:
                    import traceback
                    print(f"Detailed error: {traceback.format_exc()}")

        except KeyboardInterrupt:
            print("\n\nProgram interrupted. Goodbye!")
            break
        except EOFError:
            print("\n\nGoodbye!")
            break

        print("\n" + "=" * 50 + "\n")

if __name__ == "__main__":
    main()