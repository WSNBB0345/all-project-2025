"""
项目配置文件
Project Configuration
"""

import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

# 数据库配置
DATABASE_CONFIG = {
    'path': PROJECT_ROOT / 'data' / 'ip_database.db',
    'cache_days': 7,
    'backup_enabled': True,
    'backup_path': PROJECT_ROOT / 'data' / 'backups'
}

# API配置
API_CONFIG = {
    'timeout': 15,
    'max_workers': 3,
    'retry_attempts': 3,
    'rate_limit_delay': 1.0,

    # 地理位置API（使用可访问的服务）
    'geo_apis': [
        'https://ipinfo.io/{ip}/json',
        'https://ipapi.co/{ip}/json/',
        'https://api.ipgeolocation.io/ipgeo?apiKey=demo&ip={ip}',
        'https://ipapi.is/{ip}/json'
    ],

    # 威胁情报API
    'threat_apis': {
        'virustotal': {
            'url': 'https://www.virustotal.com/vtapi/v2/ip-address/report',
            'api_key': None  # 需要在环境变量中设置
        },
        'abuseipdb': {
            'url': 'https://api.abuseipdb.com/api/v2/check',
            'api_key': None  # 需要在环境变量中设置
        }
    }
}

# 扫描配置
SCAN_CONFIG = {
    'common_ports': [21, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995, 8080, 8443],
    'port_timeout': 2,
    'max_concurrent_ports': 20
}

# 分类配置
CLASSIFICATION_CONFIG = {
    'high_risk_countries': ['CN', 'RU', 'KP', 'IR'],
    'hosting_keywords': [
        'hosting', 'server', 'datacenter', 'cloud', 'dedicated',
        'vps', 'colocation', 'aws', 'azure', 'gcp', 'digitalocean',
        'vultr', 'linode', 'ovh', 'hetzner'
    ],
    'vpn_keywords': [
        'vpn', 'nordvpn', 'expressvpn', 'cyberghost', 'surfshark',
        'private internet access', 'mullvad', 'protonvpn'
    ],
    'threat_feeds': {
        'malware_domains': set(),
        'phishing_domains': set(),
        'botnet_ips': set(),
        'tor_exit_nodes': set(),
        'vpn_providers': set()
    }
}

# 威胁等级配置
THREAT_LEVELS = {
    'low': {'range': (70, 100), 'color': 'green'},
    'medium': {'range': (40, 69), 'color': 'yellow'},
    'high': {'range': (20, 39), 'color': 'orange'},
    'critical': {'range': (0, 19), 'color': 'red'}
}

# 日志配置
LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'log_dir': PROJECT_ROOT / 'logs',
    'max_file_size': 10 * 1024 * 1024,  # 10MB
    'backup_count': 5
}

# 报告配置
REPORT_CONFIG = {
    'output_dir': PROJECT_ROOT / 'reports',
    'format': 'txt',
    'include_maps': True,
    'map_base_url': 'https://ipinfo.io/{ip}'
}

# 浏览器配置
BROWSER_CONFIG = {
    'auto_open': True,
    'delay_seconds': 2,
    'open_maps': True
}

# 安全配置
SECURITY_CONFIG = {
    'max_requests_per_minute': 60,
    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'respect_robots_txt': True
}

# 开发配置
DEV_CONFIG = {
    'debug': False,
    'testing_mode': False,
    'mock_apis': False
}