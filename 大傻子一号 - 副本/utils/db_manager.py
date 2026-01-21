#!/usr/bin/env python3
"""
数据库管理工具
Database Management Tool
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import argparse
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class DatabaseManager:
    """数据库管理类"""

    def __init__(self, db_path: str = "data/ip_database.db"):
        self.db_path = db_path
        self._ensure_data_directory()
        self._init_database()

    def _ensure_data_directory(self):
        """确保数据目录存在"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def _init_database(self):
        """初始化数据库"""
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
                is_hosting BOOLEAN,
                is_vpn BOOLEAN,
                is_tor BOOLEAN,
                threat_level TEXT,
                reputation_score INTEGER,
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

    def add_ip(self, ip_data: Dict) -> bool:
        """添加IP信息"""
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
                ip_data.get('ip'),
                ip_data.get('hostname'),
                ip_data.get('country'),
                ip_data.get('country_code'),
                ip_data.get('region'),
                ip_data.get('city'),
                ip_data.get('isp'),
                ip_data.get('org'),
                ip_data.get('as_number'),
                ip_data.get('as_name'),
                ip_data.get('is_hosting', False),
                ip_data.get('is_vpn', False),
                ip_data.get('is_tor', False),
                ip_data.get('threat_level'),
                ip_data.get('reputation_score', 50),
                ip_data.get('first_seen'),
                ip_data.get('last_seen'),
                json.dumps(ip_data.get('ports_open', [])),
                json.dumps(ip_data.get('technologies', [])),
                json.dumps(ip_data.get('categories', [])),
                json.dumps(ip_data.get('raw_data', {}))
            ))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"添加IP失败: {e}")
            return False

    def get_ip(self, ip: str) -> Optional[Dict]:
        """获取单个IP信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('SELECT * FROM ip_info WHERE ip = ?', (ip,))
            row = cursor.fetchone()
            conn.close()

            if row:
                columns = [
                    'ip', 'hostname', 'country', 'country_code', 'region', 'city',
                    'isp', 'org', 'as_number', 'as_name', 'is_hosting', 'is_vpn',
                    'is_tor', 'threat_level', 'reputation_score', 'first_seen',
                    'last_seen', 'ports_open', 'technologies', 'categories', 'raw_data'
                ]

                result = dict(zip(columns, row))
                result['ports_open'] = json.loads(result['ports_open'] or '[]')
                result['technologies'] = json.loads(result['technologies'] or '[]')
                result['categories'] = json.loads(result['categories'] or '[]')
                result['raw_data'] = json.loads(result['raw_data'] or '{}')

                return result
            return None
        except Exception as e:
            print(f"获取IP信息失败: {e}")
            return None

    def search_ips(self,
                   country: str = None,
                   threat_level: str = None,
                   isp: str = None,
                   limit: int = 50) -> List[Dict]:
        """搜索IP信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            query = "SELECT * FROM ip_info WHERE 1=1"
            params = []

            if country:
                query += " AND country_code = ?"
                params.append(country.upper())

            if threat_level:
                query += " AND threat_level = ?"
                params.append(threat_level.lower())

            if isp:
                query += " AND isp LIKE ?"
                params.append(f"%{isp}%")

            query += " ORDER BY last_seen DESC LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()

            columns = [
                'ip', 'hostname', 'country', 'country_code', 'region', 'city',
                'isp', 'org', 'as_number', 'as_name', 'is_hosting', 'is_vpn',
                'is_tor', 'threat_level', 'reputation_score', 'first_seen',
                'last_seen', 'ports_open', 'technologies', 'categories', 'raw_data'
            ]

            results = []
            for row in rows:
                result = dict(zip(columns, row))
                result['ports_open'] = json.loads(result['ports_open'] or '[]')
                result['technologies'] = json.loads(result['technologies'] or '[]')
                result['categories'] = json.loads(result['categories'] or '[]')
                result['raw_data'] = json.loads(result['raw_data'] or '{}')
                results.append(result)

            return results
        except Exception as e:
            print(f"搜索失败: {e}")
            return []

    def get_statistics(self) -> Dict:
        """获取数据库统计信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 总IP数量
            cursor.execute("SELECT COUNT(*) FROM ip_info")
            total_ips = cursor.fetchone()[0]

            # 按国家统计
            cursor.execute("""
                SELECT country_code, COUNT(*)
                FROM ip_info
                WHERE country_code != ''
                GROUP BY country_code
                ORDER BY COUNT(*) DESC
                LIMIT 10
            """)
            country_stats = cursor.fetchall()

            # 按威胁等级统计
            cursor.execute("""
                SELECT threat_level, COUNT(*)
                FROM ip_info
                GROUP BY threat_level
                ORDER BY COUNT(*) DESC
            """)
            threat_stats = cursor.fetchall()

            # 按ISP统计
            cursor.execute("""
                SELECT isp, COUNT(*)
                FROM ip_info
                WHERE isp != ''
                GROUP BY isp
                ORDER BY COUNT(*) DESC
                LIMIT 10
            """)
            isp_stats = cursor.fetchall()

            # 最近更新
            cursor.execute("""
                SELECT last_seen FROM ip_info
                ORDER BY last_seen DESC
                LIMIT 1
            """)
            last_update = cursor.fetchone()

            conn.close()

            return {
                'total_ips': total_ips,
                'country_stats': country_stats,
                'threat_stats': threat_stats,
                'isp_stats': isp_stats,
                'last_update': last_update[0] if last_update else None
            }
        except Exception as e:
            print(f"获取统计信息失败: {e}")
            return {}

    def export_data(self, output_file: str, format_type: str = "json") -> bool:
        """导出数据"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM ip_info")
            rows = cursor.fetchall()
            conn.close()

            columns = [
                'ip', 'hostname', 'country', 'country_code', 'region', 'city',
                'isp', 'org', 'as_number', 'as_name', 'is_hosting', 'is_vpn',
                'is_tor', 'threat_level', 'reputation_score', 'first_seen',
                'last_seen', 'ports_open', 'technologies', 'categories', 'raw_data'
            ]

            data = []
            for row in rows:
                item = dict(zip(columns, row))
                # 解析JSON字段
                item['ports_open'] = json.loads(item['ports_open'] or '[]')
                item['technologies'] = json.loads(item['technologies'] or '[]')
                item['categories'] = json.loads(item['categories'] or '[]')
                data.append(item)

            if format_type.lower() == 'json':
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2, default=str)
            elif format_type.lower() == 'csv':
                import csv
                with open(output_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=columns)
                    writer.writeheader()
                    for item in data:
                        writer.writerow(item)

            print(f"数据已导出到: {output_file}")
            return True
        except Exception as e:
            print(f"导出失败: {e}")
            return False

    def clean_old_data(self, days: int = 30) -> int:
        """清理旧数据"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cutoff_date = datetime.now() - timedelta(days=days)
            cursor.execute("""
                DELETE FROM ip_info
                WHERE last_seen < ?
            """, (cutoff_date,))

            deleted_count = cursor.rowcount
            conn.commit()
            conn.close()

            print(f"已清理 {deleted_count} 条旧数据")
            return deleted_count
        except Exception as e:
            print(f"清理数据失败: {e}")
            return 0

def main():
    """命令行工具"""
    parser = argparse.ArgumentParser(description="IP追踪数据库管理工具")
    parser.add_argument('--db-path', default='data/ip_database.db', help='数据库文件路径')

    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    # 查询IP
    search_parser = subparsers.add_parser('search', help='搜索IP')
    search_parser.add_argument('--country', help='按国家代码搜索')
    search_parser.add_argument('--threat', help='按威胁等级搜索')
    search_parser.add_argument('--isp', help='按ISP搜索')
    search_parser.add_argument('--limit', type=int, default=50, help='结果数量限制')

    # 统计信息
    subparsers.add_parser('stats', help='显示统计信息')

    # 导出数据
    export_parser = subparsers.add_parser('export', help='导出数据')
    export_parser.add_argument('output', help='输出文件路径')
    export_parser.add_argument('--format', choices=['json', 'csv'], default='json', help='导出格式')

    # 清理数据
    clean_parser = subparsers.add_parser('clean', help='清理旧数据')
    clean_parser.add_argument('--days', type=int, default=30, help='保留天数')

    # 查看IP详情
    detail_parser = subparsers.add_parser('detail', help='查看IP详情')
    detail_parser.add_argument('ip', help='IP地址')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    db_manager = DatabaseManager(args.db_path)

    if args.command == 'search':
        results = db_manager.search_ips(
            country=args.country,
            threat_level=args.threat,
            isp=args.isp,
            limit=args.limit
        )

        if results:
            print(f"找到 {len(results)} 个结果:")
            print("-" * 100)
            for result in results:
                print(f"IP: {result['ip']} | {result.get('hostname', '')}")
                print(f"位置: {result.get('city', '')}, {result.get('country', '')} ({result.get('country_code', '')})")
                print(f"ISP: {result.get('isp', '')}")
                print(f"威胁等级: {result.get('threat_level', '')} | 声誉分数: {result.get('reputation_score', '')}")
                print(f"最后更新: {result.get('last_seen', '')}")
                print("-" * 100)
        else:
            print("未找到匹配的结果")

    elif args.command == 'stats':
        stats = db_manager.get_statistics()
        print("数据库统计信息")
        print("=" * 50)
        print(f"总IP数量: {stats.get('total_ips', 0)}")

        if stats.get('last_update'):
            print(f"最后更新: {stats['last_update']}")

        print("\n按国家统计 (Top 10):")
        for country, count in stats.get('country_stats', []):
            print(f"  {country}: {count}")

        print("\n按威胁等级统计:")
        for level, count in stats.get('threat_stats', []):
            print(f"  {level}: {count}")

        print("\n按ISP统计 (Top 10):")
        for isp, count in stats.get('isp_stats', []):
            print(f"  {isp}: {count}")

    elif args.command == 'export':
        if db_manager.export_data(args.output, args.format):
            print("导出成功!")
        else:
            print("导出失败!")

    elif args.command == 'clean':
        db_manager.clean_old_data(args.days)

    elif args.command == 'detail':
        ip_info = db_manager.get_ip(args.ip)
        if ip_info:
            print(f"IP详细信息: {args.ip}")
            print("=" * 50)
            print(f"主机名: {ip_info.get('hostname', 'N/A')}")
            print(f"位置: {ip_info.get('city', 'N/A')}, {ip_info.get('region', 'N/A')}, {ip_info.get('country', 'N/A')}")
            print(f"ISP: {ip_info.get('isp', 'N/A')}")
            print(f"组织: {ip_info.get('org', 'N/A')}")
            print(f"AS: {ip_info.get('as_number', 'N/A')} - {ip_info.get('as_name', 'N/A')}")
            print(f"威胁等级: {ip_info.get('threat_level', 'N/A')}")
            print(f"声誉分数: {ip_info.get('reputation_score', 'N/A')}")

            if ip_info.get('is_hosting'):
                print("🖥️  主机服务商")
            if ip_info.get('is_vpn'):
                print("🔒 VPN服务")
            if ip_info.get('is_tor'):
                print("🧅 Tor出口节点")

            if ip_info.get('ports_open'):
                print(f"开放端口: {', '.join(map(str, ip_info['ports_open']))}")

            if ip_info.get('technologies'):
                print(f"技术: {', '.join(ip_info['technologies'])}")

            if ip_info.get('categories'):
                print(f"分类: {', '.join(ip_info['categories'])}")

            print(f"首次记录: {ip_info.get('first_seen', 'N/A')}")
            print(f"最后更新: {ip_info.get('last_seen', 'N/A')}")
        else:
            print(f"未找到IP: {args.ip}")

if __name__ == "__main__":
    main()