#!/usr/bin/env python3
"""
IP追踪分类工具
IP Tracking and Classification Tool

自主获取网站IP并进行多维度分类分析
"""

import socket
import requests
import json
import re
import time
import threading
import webbrowser
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse
from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import sqlite3
import ipaddress
import subprocess
import platform
import os

@dataclass
class IPInfo:
    """IP信息数据类"""
    ip: str
    hostname: str
    country: str
    country_code: str
    region: str
    city: str
    isp: str
    org: str
    as_number: str
    as_name: str
    is_hosting: bool
    is_vpn: bool
    is_tor: bool
    threat_level: str
    reputation_score: int
    first_seen: Optional[datetime]
    last_seen: datetime
    ports_open: List[int]
    technologies: List[str]
    categories: List[str]

class IPDatabase:
    """IP信息本地数据库"""

    def __init__(self, db_path: str = None):
        if db_path is None:
            # 设置相对于项目根目录的数据库路径
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            data_dir = os.path.join(project_root, 'data')
            os.makedirs(data_dir, exist_ok=True)
            db_path = os.path.join(data_dir, 'ip_database.db')

        self.db_path = db_path
        self._init_database()

    def _init_database(self):
        """初始化数据库"""
        try:
            # 确保数据库目录存在
            db_dir = os.path.dirname(self.db_path)
            if db_dir:
                os.makedirs(db_dir, exist_ok=True)

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS ip_info (
                    ip TEXT PRIMARY KEY,
                    hostname TEXT,
                    country TEXT,
                    country_code TEXT,
                    region TEXT,
                    city TEXT,
                    isp TEXT,
                    org TEXT,
                    as_number TEXT,
                    as_name TEXT,
                    is_hosting BOOLEAN DEFAULT 0,
                    is_vpn BOOLEAN DEFAULT 0,
                    is_tor BOOLEAN DEFAULT 0,
                    threat_level TEXT DEFAULT 'unknown',
                    reputation_score INTEGER DEFAULT 50,
                    first_seen TIMESTAMP,
                    last_seen TIMESTAMP,
                    ports_open TEXT,
                    technologies TEXT,
                    categories TEXT,
                    raw_data TEXT
                )
            ''')

            conn.commit()
            conn.close()
            print(f"[DB] Database initialized: {self.db_path}")

        except Exception as e:
            print(f"[ERROR] Database initialization failed: {e}")
            raise

    def save_ip_info(self, ip_info: IPInfo, raw_data: str = ""):
        """保存IP信息到数据库"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT OR REPLACE INTO ip_info
                (ip, hostname, country, country_code, region, city, isp, org,
                 as_number, as_name, is_hosting, is_vpn, is_tor, threat_level,
                 reputation_score, first_seen, last_seen, ports_open, technologies,
                 categories, raw_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                ip_info.ip, ip_info.hostname, ip_info.country, ip_info.country_code,
                ip_info.region, ip_info.city, ip_info.isp, ip_info.org,
                ip_info.as_number, ip_info.as_name, ip_info.is_hosting,
                ip_info.is_vpn, ip_info.is_tor, ip_info.threat_level,
                ip_info.reputation_score, ip_info.first_seen, ip_info.last_seen,
                json.dumps(ip_info.ports_open), json.dumps(ip_info.technologies),
                json.dumps(ip_info.categories), raw_data
            ))

            conn.commit()
            conn.close()
            print(f"[DB] Saved IP info: {ip_info.ip}")

        except Exception as e:
            print(f"[ERROR] Failed to save IP info: {e}")
            # 不抛出异常，允许程序继续运行

    def get_ip_info(self, ip: str) -> Optional[IPInfo]:
        """从数据库获取IP信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('SELECT * FROM ip_info WHERE ip = ?', (ip,))
            row = cursor.fetchone()
            conn.close()

            if row:
                try:
                    # 安全解析JSON数据，确保类型正确
                    ports_open = json.loads(row[17]) if row[17] else []
                    technologies = json.loads(row[18]) if row[18] else []
                    categories = json.loads(row[19]) if row[19] else []

                    # 确保数据类型正确
                    if not isinstance(ports_open, list):
                        print(f"[WARN] ports_open is not a list, got {type(ports_open)}")
                        ports_open = []
                    if not isinstance(technologies, list):
                        print(f"[WARN] technologies is not a list, got {type(technologies)}")
                        technologies = []
                    if not isinstance(categories, list):
                        print(f"[WARN] categories is not a list, got {type(categories)}")
                        categories = []

                    return IPInfo(
                        ip=row[0], hostname=row[1] or "", country=row[2] or "", country_code=row[3] or "",
                        region=row[4] or "", city=row[5] or "", isp=row[6] or "", org=row[7] or "",
                        as_number=row[8] or "", as_name=row[9] or "", is_hosting=bool(row[10]),
                        is_vpn=bool(row[11]), is_tor=bool(row[12]), threat_level=row[13] or "unknown",
                        reputation_score=row[14] or 50, first_seen=row[15], last_seen=row[16],
                        ports_open=ports_open, technologies=technologies,
                        categories=categories
                    )
                except (json.JSONDecodeError, TypeError, ValueError) as e:
                    print(f"[ERROR] Parsing data for IP {ip}: {e}")
                    return None
            return None

        except Exception as e:
            print(f"[ERROR] Database read error for IP {ip}: {e}")
            return None

class IPT_tracker:
    """IP追踪分类器主类"""

    def __init__(self):
        self.db = IPDatabase()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

        # 已知威胁IP数据库
        self.threat_feeds = {
            'malware_domains': set(),
            'phishing_domains': set(),
            'botnet_ips': set(),
            'tor_exit_nodes': set(),
            'vpn_providers': set()
        }

        # 主机服务商特征
        self.hosting_keywords = [
            'hosting', 'server', 'datacenter', 'cloud', 'dedicated',
            'vps', 'colocation', 'aws', 'azure', 'gcp', 'digitalocean',
            'vultr', 'linode', 'ovh', 'hetzner'
        ]

        # VPN提供商特征
        self.vpn_keywords = [
            'vpn', 'nordvpn', 'expressvpn', 'cyberghost', 'surfshark',
            'private internet access', 'mullvad', 'protonvpn'
        ]

    def extract_ips_from_url(self, url: str) -> List[str]:
        """从URL提取所有相关IP地址"""
        ips = set()

        try:
            parsed = urlparse(url)
            hostname = parsed.netloc.split(':')[0]

            # 1. 解析主机名到IP
            try:
                host_ip = socket.gethostbyname(hostname)
                ips.add(host_ip)
            except socket.gaierror:
                pass

            # 2. 检查URL中是否包含IP
            ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
            url_ips = re.findall(ip_pattern, url)
            ips.update(url_ips)

            # 3. 检查子域名
            subdomains = self._extract_subdomains(hostname)
            for subdomain in subdomains:
                try:
                    sub_ip = socket.gethostbyname(subdomain)
                    ips.add(sub_ip)
                except socket.gaierror:
                    continue

        except Exception as e:
            print(f"Error extracting IPs: {e}")

        return list(ips)

    def _extract_subdomains(self, domain: str) -> List[str]:
        """提取子域名"""
        subdomains = []
        parts = domain.split('.')

        if len(parts) > 2:
            # 生成常见的子域名
            common_subs = ['www', 'mail', 'ftp', 'admin', 'api', 'cdn', 'static']
            for sub in common_subs:
                subdomains.append(f"{sub}.{'.'.join(parts[-2:])}")

        return subdomains

    def track_ip(self, ip: str) -> IPInfo:
        """追踪单个IP地址的详细信息"""
        print(f"[TRACK] Tracking IP: {ip}")

        # 验证IP地址格式
        try:
            ipaddress.ip_address(ip)
        except ValueError:
            raise ValueError(f"Invalid IP address: {ip}")

        # 检查数据库
        try:
            cached_info = self.db.get_ip_info(ip)
            if cached_info and (datetime.now() - cached_info.last_seen).days < 7:
                print(f"[CACHE] Using cached data from database: {ip}")
                cached_info.last_seen = datetime.now()
                return cached_info
        except Exception as e:
            print(f"[WARN] Database access failed: {e}")

        # 创建IP信息对象
        try:
            hostname = self._resolve_hostname(ip)
        except Exception:
            hostname = ""

        ip_info = IPInfo(
            ip=ip,
            hostname=hostname,
            country="", country_code="", region="", city="",
            isp="", org="", as_number="", as_name="",
            is_hosting=False, is_vpn=False, is_tor=False,
            threat_level="unknown", reputation_score=50,
            first_seen=datetime.now(), last_seen=datetime.now(),
            ports_open=[], technologies=[], categories=[]
        )

        print("[INFO] Getting IP information...")

        # 并行获取信息
        try:
            with ThreadPoolExecutor(max_workers=3) as executor:  # 减少并发数
                futures = {}

                # 地理位置信息
                futures['geo'] = executor.submit(self._get_geolocation, ip)

                # 端口扫描
                futures['ports'] = executor.submit(self._scan_ports, ip)

                # 威胁情报
                futures['threat'] = executor.submit(self._check_threat_intelligence, ip)

                # 技术识别
                futures['tech'] = executor.submit(self._identify_technologies, ip)

                # 收集结果
                for key, future in futures.items():
                    try:
                        result = future.result(timeout=15)  # 减少超时时间
                        if key == 'geo':
                            self._update_geo_info(ip_info, result)
                            print(f"[GEO] Location: {ip_info.country}")
                        elif key == 'ports':
                            ip_info.ports_open = result
                            if result:
                                print(f"[PORTS] Open ports: {', '.join(map(str, result))}")
                        elif key == 'threat':
                            self._update_threat_info(ip_info, result)
                        elif key == 'tech':
                            ip_info.technologies = result
                            if result:
                                print(f"[TECH] Detected technologies: {', '.join(result)}")
                    except Exception as e:
                        print(f"[WARN] Failed to get {key} info: {e}")

        except Exception as e:
            print(f"[ERROR] Concurrent info gathering failed: {e}")

        # 分类和评分
        try:
            ip_info.categories = self._classify_ip(ip_info)
            ip_info.reputation_score = self._calculate_reputation_score(ip_info)
            ip_info.threat_level = self._determine_threat_level(ip_info.reputation_score)
        except Exception as e:
            print(f"[WARN] Classification/scoring failed: {e}")

        # 保存到数据库
        try:
            self.db.save_ip_info(ip_info)
            print("[SUCCESS] Information saved to database")
        except Exception as e:
            print(f"[WARN] Failed to save to database: {e}")

        return ip_info

    def _resolve_hostname(self, ip: str) -> str:
        """解析IP的主机名"""
        try:
            return socket.gethostbyaddr(ip)[0]
        except socket.herror:
            return ""

    def _get_geolocation(self, ip: str) -> Dict:
        """获取IP地理位置信息"""
        geo_apis = [
            f"http://ip-api.com/json/{ip}",
            f"http://ipinfo.io/{ip}/json",
            f"https://freegeoip.app/json/{ip}"
        ]

        for api in geo_apis:
            try:
                response = self.session.get(api, timeout=10)
                if response.status_code == 200:
                    return response.json()
            except Exception:
                continue

        return {}

    def _update_geo_info(self, ip_info: IPInfo, geo_data: Dict):
        """更新地理位置信息"""
        ip_info.country = geo_data.get('country', '')
        ip_info.country_code = geo_data.get('countryCode', geo_data.get('country', '')[:2])
        ip_info.region = geo_data.get('regionName', geo_data.get('region', ''))
        ip_info.city = geo_data.get('city', '')
        ip_info.isp = geo_data.get('isp', '')
        ip_info.org = geo_data.get('org', '')

        if 'as' in geo_data:
            as_info = geo_data['as'].split(' ')[0]
            ip_info.as_number = as_info
            ip_info.as_name = ' '.join(geo_data['as'].split(' ')[1:])

    def _get_whois_info(self, ip: str) -> Dict:
        """获取WHOIS信息"""
        try:
            # 使用系统whois命令
            result = subprocess.run(['whois', ip], capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                return self._parse_whois_output(result.stdout)
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        # 备用API
        try:
            response = self.session.get(f"https://rdap.org/ip/{ip}", timeout=10)
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass

        return {}

    def _parse_whois_output(self, whois_text: str) -> Dict:
        """解析WHOIS输出"""
        info = {}

        # 简单的文本解析
        patterns = {
            'organization': r'(?i)organization:\s*(.+)',
            'netname': r'(?i)netname:\s*(.+)',
            'country': r'(?i)country:\s*(.+)',
            'created': r'(?i)created:\s*(.+)',
            'updated': r'(?i)updated:\s*(.+)'
        }

        for key, pattern in patterns.items():
            match = re.search(pattern, whois_text)
            if match:
                info[key] = match.group(1).strip()

        return info

    def _update_whois_info(self, ip_info: IPInfo, whois_data: Dict):
        """更新WHOIS信息"""
        if 'org' in whois_data:
            ip_info.org = whois_data['org']
        if 'organization' in whois_data:
            ip_info.org = whois_data['organization']

    def _scan_ports(self, ip: str) -> List[int]:
        """扫描常用端口"""
        common_ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995]
        open_ports = []

        def check_port(port):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                result = sock.connect_ex((ip, port))
                sock.close()
                return port if result == 0 else None
            except:
                return None

        # 使用线程池并行扫描
        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = [executor.submit(check_port, port) for port in common_ports]
            for future in as_completed(futures):
                port = future.result()
                if port:
                    open_ports.append(port)

        return open_ports

    def _check_threat_intelligence(self, ip: str) -> Dict:
        """检查威胁情报数据库"""
        threat_info = {
            'is_malicious': False,
            'sources': [],
            'categories': []
        }

        # 检查本地威胁数据库
        for threat_type, ip_set in self.threat_feeds.items():
            if ip in ip_set:
                threat_info['is_malicious'] = True
                threat_info['sources'].append(threat_type)
                threat_info['categories'].append(threat_type)

        # 检查在线威胁情报
        try:
            # VirusTotal API (需要API密钥)
            vt_url = f"https://www.virustotal.com/vtapi/v2/ip-address/report"
            params = {'apikey': 'YOUR_API_KEY', 'ip': ip}
            response = self.session.get(vt_url, params=params, timeout=10)

            if response.status_code == 200:
                vt_data = response.json()
                if vt_data.get('positives', 0) > 0:
                    threat_info['is_malicious'] = True
                    threat_info['sources'].append('virustotal')
                    threat_info['categories'].append('malicious')
        except Exception:
            pass

        return threat_info

    def _identify_technologies(self, ip: str) -> List[str]:
        """识别IP使用的技术"""
        technologies = []

        # 尝试HTTP服务识别
        try:
            response = self.session.get(f"http://{ip}", timeout=5)
            headers = response.headers

            # 识别Web服务器
            server = headers.get('Server', '').lower()
            if 'nginx' in server:
                technologies.append('Nginx')
            elif 'apache' in server:
                technologies.append('Apache')
            elif 'iis' in server:
                technologies.append('IIS')

            # 识别技术栈
            if 'x-powered-by' in headers:
                technologies.append(headers['x-powered-by'])

        except Exception:
            pass

        # 基于端口识别服务
        try:
            response = self.session.get(f"https://{ip}", timeout=5)
            if 'SSL' in response.url or response.url.startswith('https'):
                technologies.append('HTTPS')
        except Exception:
            pass

        return technologies

    def _update_threat_info(self, ip_info: IPInfo, threat_data: Dict):
        """更新威胁信息"""
        categories = threat_data.get('categories', [])
        if isinstance(categories, list):
            ip_info.is_tor = 'tor_exit_nodes' in categories
        else:
            ip_info.is_tor = False

        # 检查VPN
        isp_lower = ip_info.isp.lower()
        if any(vpn in isp_lower for vpn in self.vpn_keywords):
            ip_info.is_vpn = True

        # 检查主机服务
        if any(hosting in isp_lower for hosting in self.hosting_keywords):
            ip_info.is_hosting = True

    def _classify_ip(self, ip_info: IPInfo) -> List[str]:
        """对IP进行分类"""
        categories = []

        # 确保端口列表是正确的类型
        if not isinstance(ip_info.ports_open, list):
            print(f"Warning: ports_open is not a list, got {type(ip_info.ports_open)}")
            ip_info.ports_open = []

        # 确保技术列表是正确的类型
        if not isinstance(ip_info.technologies, list):
            print(f"Warning: technologies is not a list, got {type(ip_info.technologies)}")
            ip_info.technologies = []

        # 基于地理位置分类
        if ip_info.country:
            categories.append(f"country:{ip_info.country_code}")

        # 基于ISP分类
        if ip_info.is_hosting:
            categories.append("hosting")
        if ip_info.is_vpn:
            categories.append("vpn")
        if ip_info.is_tor:
            categories.append("tor")

        # 基于端口分类 - 安全检查
        if isinstance(ip_info.ports_open, list):
            if 80 in ip_info.ports_open or 443 in ip_info.ports_open:
                categories.append("web_server")
            if 22 in ip_info.ports_open:
                categories.append("ssh")
            if 21 in ip_info.ports_open:
                categories.append("ftp")

        # 基于技术分类 - 安全检查
        if isinstance(ip_info.technologies, list) and ip_info.technologies:
            categories.extend([f"tech:{tech.lower()}" for tech in ip_info.technologies])

        return categories

    def _calculate_reputation_score(self, ip_info: IPInfo) -> int:
        """计算IP声誉分数 (0-100)"""
        score = 50  # 基础分数

        # 地理位置
        high_risk_countries = ['CN', 'RU', 'KP', 'IR']
        if ip_info.country_code in high_risk_countries:
            score -= 15

        # 主机类型
        if ip_info.is_hosting:
            score -= 10
        if ip_info.is_vpn:
            score -= 20
        if ip_info.is_tor:
            score -= 30

        # 开放端口 - 安全检查
        if isinstance(ip_info.ports_open, list):
            if len(ip_info.ports_open) > 5:
                score -= 10
            if 22 in ip_info.ports_open:  # SSH
                score -= 5

        # 域名年龄 (如果有WHOIS信息)
        # 这里简化处理

        return max(0, min(100, score))

    def _determine_threat_level(self, score: int) -> str:
        """根据分数确定威胁等级"""
        if score >= 70:
            return "low"
        elif score >= 40:
            return "medium"
        elif score >= 20:
            return "high"
        else:
            return "critical"

    def track_url(self, url: str) -> Dict:
        """追踪URL中的所有IP"""
        print(f"Starting URL tracking: {url}")

        # 提取IP
        ips = self.extract_ips_from_url(url)
        print(f"Found {len(ips)} IP addresses")

        # 追踪每个IP
        results = {}
        for ip in ips:
            try:
                ip_info = self.track_ip(ip)
                results[ip] = ip_info
                time.sleep(1)  # 避免请求过快
            except Exception as e:
                print(f"Failed to track IP {ip}: {e}")
                results[ip] = {"error": str(e)}

        return {
            'url': url,
            'ips_found': ips,
            'ip_details': results,
            'timestamp': datetime.now().isoformat()
        }

    def generate_report(self, tracking_result: Dict) -> str:
        """生成详细的追踪报告"""
        report = f"""
IP Tracking Analysis Report
{'='*60}

Target URL: {tracking_result['url']}
Analysis Time: {tracking_result['timestamp']}
IPs Found: {len(tracking_result['ips_found'])}

{'─'*60}

IP Detailed Analysis:
"""

        for ip, details in tracking_result['ip_details'].items():
            # 检查是否有错误
            if isinstance(details, dict) and 'error' in details:
                report += f"\n[ERROR] {ip}: {details['error']}\n"
                continue
            elif hasattr(details, 'error') and details.error:
                report += f"\n[ERROR] {ip}: {details.error}\n"
                continue

            # 确保details是IPInfo对象
            if not hasattr(details, 'ip'):
                report += f"\n[ERROR] {ip}: Invalid IP information format\n"
                continue

            report += f"\nIP: {details.ip}"
            if details.hostname:
                report += f" ({details.hostname})"

            report += f"""
Location: {details.city}, {details.region}, {details.country} ({details.country_code})
ISP: {details.isp}
Organization: {details.org}
AS: {details.as_number} - {details.as_name}
Threat Level: {details.threat_level}
Reputation Score: {details.reputation_score}/100
"""

            if details.is_hosting:
                report += "- Hosting Provider\n"
            if details.is_vpn:
                report += "- VPN Service\n"
            if details.is_tor:
                report += "- Tor Exit Node\n"

            if details.ports_open:
                report += f"- Open Ports: {', '.join(map(str, details.ports_open))}\n"

            if details.technologies:
                report += f"- Technologies: {', '.join(details.technologies)}\n"

            if details.categories:
                report += f"- Categories: {', '.join(details.categories)}\n"

        report += f"\n{'='*60}\n"
        return report