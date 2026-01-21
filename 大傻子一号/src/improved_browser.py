#!/usr/bin/env python3
"""
改进的浏览器打开模块
提供更可靠的浏览器打开功能，包含多种备用方案
"""

import webbrowser
import platform
import subprocess
import time
import urllib.request
import urllib.error
from urllib.parse import urlparse

class BrowserManager:
    def __init__(self):
        self.system = platform.system()
        self.debug = False

    def log(self, message):
        """调试日志"""
        if self.debug:
            print(f"[BROWSER] {message}")

    def check_url_accessibility(self, url, timeout=5):
        """检查URL是否可访问"""
        try:
            request = urllib.request.Request(url)
            request.add_header('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')

            with urllib.request.urlopen(request, timeout=timeout) as response:
                self.log(f"URL {url} is accessible (status: {response.getcode()})")
                return True
        except urllib.error.URLError as e:
            self.log(f"URL {url} not accessible: {e}")
            return False
        except Exception as e:
            self.log(f"Error checking URL {url}: {e}")
            return False

    def open_with_webbrowser(self, url, new=0, autoraise=True):
        """使用webbrowser模块打开URL"""
        try:
            self.log(f"Opening {url} with webbrowser")
            result = webbrowser.open(url, new=new, autoraise=autoraise)
            self.log(f"webbrowser.open() result: {result}")
            return result
        except Exception as e:
            self.log(f"webbrowser.open() failed: {e}")
            return False

    def open_with_system_command(self, url):
        """使用系统命令打开URL"""
        try:
            if self.system == "Windows":
                # Windows: 使用start命令
                self.log(f"Opening {url} with Windows start command")
                subprocess.run(['start', url], shell=True, check=False)
                return True
            elif self.system == "Darwin":  # macOS
                self.log(f"Opening {url} with macOS open command")
                subprocess.run(['open', url], check=False)
                return True
            else:  # Linux等
                self.log(f"Opening {url} with xdg-open command")
                subprocess.run(['xdg-open', url], check=False)
                return True
        except Exception as e:
            self.log(f"System command failed: {e}")
            return False

    def open_with_specific_browser(self, url, browser_name=None):
        """使用特定浏览器打开URL"""
        if not browser_name:
            return False

        try:
            self.log(f"Opening {url} with specific browser: {browser_name}")
            browser = webbrowser.get(browser_name)
            result = browser.open(url)
            self.log(f"Specific browser result: {result}")
            return result
        except Exception as e:
            self.log(f"Specific browser failed: {e}")
            return False

    def open_url(self, url, retries=2, delay=1, check_accessibility=False):
        """
        智能打开URL，使用多种方法

        Args:
            url: 要打开的URL
            retries: 重试次数
            delay: 重试间隔（秒）
            check_accessibility: 是否检查URL可访问性

        Returns:
            bool: 是否成功打开
        """
        self.log(f"Attempting to open URL: {url}")

        # 检查URL格式
        parsed_url = urlparse(url)
        if not parsed_url.scheme or not parsed_url.netloc:
            self.log(f"Invalid URL format: {url}")
            return False

        # 可选：检查URL可访问性
        if check_accessibility:
            if not self.check_url_accessibility(url):
                self.log("URL is not accessible, but still attempting to open")

        # 方法1: 使用webbrowser模块
        if self.open_with_webbrowser(url):
            time.sleep(delay)
            return True

        # 方法2: 尝试特定浏览器
        common_browsers = ['google-chrome', 'chrome', 'firefox', 'edge', 'safari']
        for browser in common_browsers:
            if self.open_with_specific_browser(url, browser):
                time.sleep(delay)
                return True

        # 方法3: 使用系统命令
        if self.open_with_system_command(url):
            time.sleep(delay)
            return True

        # 重试逻辑
        for attempt in range(retries):
            self.log(f"Retry attempt {attempt + 1}/{retries}")
            if self.open_with_webbrowser(url):
                return True
            time.sleep(delay)

        self.log(f"Failed to open URL: {url}")
        return False

    def open_map_urls(self, ip_addresses, max_urls=3):
        """
        打开多个地图URL

        Args:
            ip_addresses: IP地址列表
            max_urls: 最大打开URL数量

        Returns:
            dict: 打开结果统计
        """
        if not ip_addresses:
            return {'success': 0, 'failed': 0, 'total': 0}

        # 地图服务提供商（使用可访问的服务）
        map_services = [
            ("IPInfo", "https://ipinfo.io/{ip}"),
            ("IPLocation", "https://www.iplocation.net/ip-lookup/{ip}"),
            ("DB-IP", "https://db-ip.com/{ip}"),
            ("IPAddress", "https://www.ipaddress.com/ipv4/{ip}"),
            ("Geobytes", "https://geobytes.com/iplocator/?ip={ip}")
        ]

        results = {'success': 0, 'failed': 0, 'total': 0}
        opened_urls = []

        print(f"\n=== Opening Map URLs ===")

        # 限制IP数量
        ips_to_process = ip_addresses[:max_urls]

        for i, ip in enumerate(ips_to_process):
            print(f"\nProcessing IP {i+1}/{len(ips_to_process)}: {ip}")

            # 为每个IP选择一个地图服务（轮询）
            service_name, url_template = map_services[i % len(map_services)]
            map_url = url_template.format(ip=ip)

            print(f"  Service: {service_name}")
            print(f"  URL: {map_url}")

            if self.open_url(map_url, check_accessibility=False):
                print(f"  Status: Success")
                results['success'] += 1
                opened_urls.append(map_url)
            else:
                print(f"  Status: Failed")
                results['failed'] += 1

            results['total'] += 1

            # 延迟以避免浏览器拒绝
            if i < len(ips_to_process) - 1:
                time.sleep(2)

        print(f"\n=== Results ===")
        print(f"Total URLs: {results['total']}")
        print(f"Successful: {results['success']}")
        print(f"Failed: {results['failed']}")

        if opened_urls:
            print(f"\nSuccessfully opened URLs:")
            for url in opened_urls:
                print(f"  {url}")

        return results

# 全局浏览器管理器实例
browser_manager = BrowserManager()

def open_url_improved(url, debug=False):
    """
    改进的URL打开函数（向后兼容）

    Args:
        url: 要打开的URL
        debug: 是否启用调试模式
    """
    global browser_manager
    browser_manager.debug = debug
    return browser_manager.open_url(url, retries=3, delay=1, check_accessibility=True)

def open_map_urls_improved(ip_list, debug=False):
    """
    改进的地图URL打开函数

    Args:
        ip_list: IP地址列表
        debug: 是否启用调试模式
    """
    global browser_manager
    browser_manager.debug = debug
    return browser_manager.open_map_urls(ip_list, max_urls=3)

# 向后兼容的函数
def open_url_in_browser(url):
    """向后兼容的浏览器打开函数"""
    try:
        print(f"[BROWSER] Opening: {url}")
        return open_url_improved(url, debug=False)
    except Exception as e:
        print(f"[ERROR] Cannot open browser: {e}")
        return False

if __name__ == "__main__":
    # 测试代码
    print("Testing improved browser functions...")

    # 测试单个URL
    test_url = "https://www.google.com"
    print(f"\nTesting single URL: {test_url}")
    result = open_url_improved(test_url, debug=True)
    print(f"Result: {result}")

    # 测试地图URL
    test_ips = ["8.8.8.8", "1.1.1.1"]
    print(f"\nTesting map URLs for IPs: {test_ips}")
    results = open_map_urls_improved(test_ips, debug=True)
    print(f"Map results: {results}")

    print("\nTest completed!")