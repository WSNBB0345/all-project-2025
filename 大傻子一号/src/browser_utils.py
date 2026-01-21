#!/usr/bin/env python3
"""
浏览器工具模块
提供可靠的浏览器打开功能
"""

import webbrowser
import platform
import subprocess
import time
import urllib.request
import urllib.error
from urllib.parse import urlparse

def safe_browser_open(url, retries=2, delay=1):
    """
    安全的浏览器打开函数，包含多种备用方案

    Args:
        url (str): 要打开的URL
        retries (int): 重试次数
        delay (int): 重试间隔

    Returns:
        bool: 是否成功打开
    """
    try:
        print(f"[BROWSER] Opening: {url}")

        # 检查URL格式
        parsed_url = urlparse(url)
        if not parsed_url.scheme or not parsed_url.netloc:
            print(f"[ERROR] Invalid URL format: {url}")
            return False

        # 方法1: 使用webbrowser模块
        for attempt in range(retries + 1):
            try:
                result = webbrowser.open(url)
                if result:
                    time.sleep(delay)
                    return True
                print(f"[BROWSER] webbrowser.open() attempt {attempt + 1} failed")
                time.sleep(delay)
            except Exception as e:
                print(f"[BROWSER] webbrowser.open() attempt {attempt + 1} error: {e}")
                time.sleep(delay)

        # 方法2: 使用系统命令
        try:
            system_name = platform.system()
            if system_name == "Windows":
                subprocess.run(['start', url], shell=True, check=False)
                print(f"[BROWSER] Opened with Windows start command")
                return True
            elif system_name == "Darwin":  # macOS
                subprocess.run(['open', url], check=False)
                print(f"[BROWSER] Opened with macOS open command")
                return True
            else:  # Linux
                subprocess.run(['xdg-open', url], check=False)
                print(f"[BROWSER] Opened with xdg-open command")
                return True
        except Exception as e:
            print(f"[BROWSER] System command failed: {e}")

        print(f"[ERROR] Failed to open URL: {url}")
        return False

    except Exception as e:
        print(f"[ERROR] Browser open failed: {e}")
        return False

def open_map_urls_for_ips(ip_list, max_ips=3):
    """
    为IP地址列表打开地图URL

    Args:
        ip_list (list): IP地址列表
        max_ips (int): 最大处理IP数量

    Returns:
        dict: 打开结果统计
    """
    if not ip_list:
        return {'success': 0, 'failed': 0, 'total': 0}

    # 多个地图服务提供商（使用可访问的服务）
    map_services = [
        ("IPInfo", "https://ipinfo.io/{ip}"),
        ("IPLocation", "https://www.iplocation.net/ip-lookup/{ip}"),
        ("DB-IP", "https://db-ip.com/{ip}"),
        ("IPAddress", "https://www.ipaddress.com/ipv4/{ip}"),
        ("Geobytes", "https://geobytes.com/iplocator/?ip={ip}")
    ]

    results = {'success': 0, 'failed': 0, 'total': 0}
    opened_count = 0

    print(f"\n=== Opening IP Location Maps ===")

    # 限制IP数量
    ips_to_process = ip_list[:max_ips]

    for i, ip in enumerate(ips_to_process):
        print(f"\n[{i+1}/{len(ips_to_process)}] Processing IP: {ip}")

        # 轮询选择地图服务
        service_name, url_template = map_services[i % len(map_services)]
        map_url = url_template.format(ip=ip)

        print(f"  Service: {service_name}")
        print(f"  URL: {map_url}")

        if safe_browser_open(map_url, retries=2, delay=2):
            print(f"  Status: SUCCESS")
            results['success'] += 1
            opened_count += 1
        else:
            print(f"  Status: FAILED")
            results['failed'] += 1

        results['total'] += 1

        # 避免浏览器阻止弹窗
        if i < len(ips_to_process) - 1:
            time.sleep(2)

    print(f"\n=== Map Opening Results ===")
    print(f"Total attempts: {results['total']}")
    print(f"Successful: {results['success']}")
    print(f"Failed: {results['failed']}")

    return results

def interactive_map_opener(ip_list, max_ips=3):
    """
    交互式地图打开功能

    Args:
        ip_list (list): IP地址列表
        max_ips (int): 最大处理IP数量
    """
    if not ip_list:
        print("No IP addresses to display on map.")
        return

    print(f"\n=== IP Location Maps ===")
    print("Available IP addresses for map viewing:")

    # 显示IP列表
    ips_to_process = ip_list[:max_ips]
    for i, ip in enumerate(ips_to_process):
        print(f"  {i+1}. {ip}")

    # 显示地图服务选项
    print(f"\nMap services:")
    map_services = [
        ("IPInfo", "https://ipinfo.io/{ip}"),
        ("IPLocation", "https://www.iplocation.net/ip-lookup/{ip}"),
        ("DB-IP", "https://db-ip.com/{ip}"),
        ("IPAddress", "https://www.ipaddress.com/ipv4/{ip}"),
        ("Geobytes", "https://geobytes.com/iplocator/?ip={ip}")
    ]
    service_names = [
        "IPInfo (https://ipinfo.io)",
        "IPLocation (https://www.iplocation.net)",
        "DB-IP (https://db-ip.com)",
        "IPAddress (https://www.ipaddress.com)",
        "Geobytes (https://geobytes.com)"
    ]
    for i, service in enumerate(service_names):
        print(f"  {i+1}. {service}")

    print(f"\nOptions:")
    print(f"  y/yes - Open maps for all IPs (recommended)")
    print(f"  n/no  - Skip map viewing")
    print(f"  1-3   - Open specific service")
    print(f"  list - Show detailed URL list")

    while True:
        try:
            choice = input("\nOpen IP location maps? (y/n/1-3/list): ").strip().lower()

            if choice in ['y', 'yes', '是']:
                # 使用所有服务
                results = open_map_urls_for_ips(ips_to_process, max_ips)
                break

            elif choice in ['n', 'no', '否']:
                print("Skipping map viewing.")
                break

            elif choice in ['1', '2', '3', '4', '5']:
                # 使用指定服务
                service_index = int(choice) - 1
                service_name, url_template = map_services[service_index]

                print(f"\nOpening maps using {service_name}:")
                for ip in ips_to_process:
                    map_url = url_template.format(ip=ip)
                    print(f"  {ip}: {map_url}")
                    safe_browser_open(map_url, retries=2, delay=2)
                    time.sleep(1)
                break

            elif choice == 'list':
                # 显示详细URL列表
                print(f"\nDetailed map URLs:")
                for i, ip in enumerate(ips_to_process):
                    print(f"\nIP: {ip}")
                    for service_name, url_template in map_services:
                        map_url = url_template.format(ip=ip)
                        print(f"  {service_name}: {map_url}")
                continue

            else:
                print("Invalid choice. Please try again.")
                continue

        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            break
        except Exception as e:
            print(f"Error processing input: {e}")
            break

# 向后兼容函数
def open_url_in_browser(url):
    """向后兼容的浏览器打开函数"""
    return safe_browser_open(url)

if __name__ == "__main__":
    # 测试代码
    print("Testing browser utilities...")

    # 测试单个URL
    test_url = "https://www.google.com"
    print(f"\nTesting single URL: {test_url}")
    result = safe_browser_open(test_url)
    print(f"Result: {result}")

    # 测试地图URL
    test_ips = ["8.8.8.8", "1.1.1.1"]
    print(f"\nTesting map URLs for: {test_ips}")
    interactive_map_opener(test_ips)

    print("\nTest completed!")