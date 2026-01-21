#!/usr/bin/env python3
"""
数据库统计信息查看器
Database Statistics Viewer
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from utils.db_manager import DatabaseManager

def main():
    try:
        print("IP Tracker Database Statistics")
        print("=" * 50)

        db_manager = DatabaseManager()
        stats = db_manager.get_statistics()

        print(f"Total IPs: {stats.get('total_ips', 0)}")

        if stats.get('last_update'):
            print(f"Last Update: {stats['last_update']}")

        print("\nTop 10 Countries:")
        for country, count in stats.get('country_stats', [])[:10]:
            print(f"  {country}: {count}")

        print("\nThreat Level Distribution:")
        for level, count in stats.get('threat_stats', []):
            print(f"  {level}: {count}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()