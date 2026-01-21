#!/usr/bin/env python3
"""
数据库交互式Shell
Interactive Database Shell
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from utils.db_manager import DatabaseManager
import cmd
import json

class DatabaseShell(cmd.Cmd):
    """数据库交互式Shell"""

    intro = """
🗄️  IP追踪数据库交互式Shell
输入 'help' 查看可用命令
输入 'quit' 退出Shell
    """

    prompt = "IP-DB> "

    def __init__(self):
        super().__init__()
        self.db_manager = DatabaseManager()

    def do_stats(self, arg):
        """显示数据库统计信息"""
        stats = self.db_manager.get_statistics()

        print("\n📊 数据库统计信息")
        print("=" * 50)
        print(f"总IP数量: {stats.get('total_ips', 0)}")

        if stats.get('last_update'):
            print(f"最后更新: {stats['last_update']}")

        print("\n🌍 按国家统计 (Top 10):")
        for country, count in stats.get('country_stats', []):
            print(f"  {country}: {count}")

        print("\n⚠️  按威胁等级统计:")
        for level, count in stats.get('threat_stats', []):
            print(f"  {level}: {count}")

        print("\n🏢 按ISP统计 (Top 10):")
        for isp, count in stats.get('isp_stats', []):
            print(f"  {isp[:40]}...: {count}")

    def do_search(self, arg):
        """搜索IP信息
        用法: search [--country CN] [--threat high] [--limit 10]
        """
        if not arg.strip():
            print("❌ 请提供搜索条件")
            return

        # 解析参数
        params = {'limit': 50}
        args = arg.split()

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

        results = self.db_manager.search_ips(**params)

        if results:
            print(f"\n🔍 找到 {len(results)} 个结果:")
            print("-" * 100)
            for result in results:
                print(f"🌐 IP: {result['ip']}")
                if result.get('hostname'):
                    print(f"   主机名: {result['hostname']}")
                print(f"📍 位置: {result.get('city', '')}, {result.get('country', '')} ({result.get('country_code', '')})")
                print(f"📡 ISP: {result.get('isp', '')}")
                print(f"⚡ 威胁等级: {result.get('threat_level', '')} | 声誉分数: {result.get('reputation_score', '')}")
                print(f"🕐 最后更新: {result.get('last_seen', '')}")
                print("-" * 100)
        else:
            print("❌ 未找到匹配的结果")

    def do_detail(self, arg):
        """查看IP详细信息
        用法: detail 8.8.8.8
        """
        if not arg.strip():
            print("❌ 请提供IP地址")
            return

        ip = arg.strip()
        ip_info = self.db_manager.get_ip(ip)

        if ip_info:
            print(f"\n🌐 IP详细信息: {ip}")
            print("=" * 60)
            print(f"主机名: {ip_info.get('hostname', 'N/A')}")
            print(f"📍 位置: {ip_info.get('city', 'N/A')}, {ip_info.get('region', 'N/A')}, {ip_info.get('country', 'N/A')}")
            print(f"📡 ISP: {ip_info.get('isp', 'N/A')}")
            print(f"🏢 组织: {ip_info.get('org', 'N/A')}")
            print(f"🔧 AS: {ip_info.get('as_number', 'N/A')} - {ip_info.get('as_name', 'N/A')}")
            print(f"⚡ 威胁等级: {ip_info.get('threat_level', 'N/A')}")
            print(f"📊 声誉分数: {ip_info.get('reputation_score', 'N/A')}")

            if ip_info.get('is_hosting'):
                print("🖥️  主机服务商")
            if ip_info.get('is_vpn'):
                print("🔒 VPN服务")
            if ip_info.get('is_tor'):
                print("🧅 Tor出口节点")

            if ip_info.get('ports_open'):
                print(f"🔌 开放端口: {', '.join(map(str, ip_info['ports_open']))}")

            if ip_info.get('technologies'):
                print(f"💻 技术: {', '.join(ip_info['technologies'])}")

            if ip_info.get('categories'):
                print(f"🏷️  分类: {', '.join(ip_info['categories'])}")

            print(f"🕐 首次记录: {ip_info.get('first_seen', 'N/A')}")
            print(f"🔄 最后更新: {ip_info.get('last_seen', 'N/A')}")
        else:
            print(f"❌ 未找到IP: {ip}")

    def do_export(self, arg):
        """导出数据
        用法: export filename.json [--format json|csv]
        """
        if not arg.strip():
            print("❌ 请提供输出文件名")
            return

        args = arg.split()
        filename = args[0]
        format_type = 'json'

        # 解析格式参数
        i = 1
        while i < len(args):
            if args[i] == '--format' and i + 1 < len(args):
                format_type = args[i + 1]
                i += 2
            else:
                i += 1

        if self.db_manager.export_data(filename, format_type):
            print(f"✅ 数据已导出到: {filename}")
        else:
            print("❌ 导出失败")

    def do_clean(self, arg):
        """清理旧数据
        用法: clean [--days 30]
        """
        days = 30

        if arg.strip():
            args = arg.split()
            i = 0
            while i < len(args):
                if args[i] == '--days' and i + 1 < len(args):
                    days = int(args[i + 1])
                    i += 2
                else:
                    i += 1

        confirm = input(f"确定要清理超过 {days} 天的数据吗? (y/N): ").strip().lower()
        if confirm in ['y', 'yes']:
            deleted_count = self.db_manager.clean_old_data(days)
            print(f"✅ 已清理 {deleted_count} 条旧数据")
        else:
            print("❌ 操作已取消")

    def do_list_countries(self, arg):
        """列出所有国家及其IP数量"""
        try:
            import sqlite3
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT country_code, country, COUNT(*)
                FROM ip_info
                WHERE country_code != ''
                GROUP BY country_code, country
                ORDER BY COUNT(*) DESC
            """)
            results = cursor.fetchall()
            conn.close()

            if results:
                print(f"\n🌍 国家统计 (共 {len(results)} 个国家):")
                print("-" * 50)
                for code, country, count in results:
                    print(f"  {code} ({country}): {count}")
            else:
                print("❌ 暂无数据")

        except Exception as e:
            print(f"❌ 查询失败: {e}")

    def do_list_threats(self, arg):
        """列出威胁等级分布"""
        try:
            import sqlite3
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT threat_level,
                       COUNT(*) as count,
                       AVG(reputation_score) as avg_score
                FROM ip_info
                GROUP BY threat_level
                ORDER BY count DESC
            """)
            results = cursor.fetchall()
            conn.close()

            if results:
                print(f"\n⚠️  威胁等级分布:")
                print("-" * 50)
                for level, count, avg_score in results:
                    print(f"  {level}: {count} 个IP (平均声誉: {avg_score:.1f})")
            else:
                print("❌ 暂无数据")

        except Exception as e:
            print(f"❌ 查询失败: {e}")

    def do_quit(self, arg):
        """退出Shell"""
        print("👋 再见!")
        return True

    def do_exit(self, arg):
        """退出Shell"""
        return self.do_quit(arg)

    def do_help(self, arg):
        """显示帮助信息"""
        print("""
📖 可用命令:

📊 数据查询:
  • stats              - 显示数据库统计信息
  • detail <IP>        - 查看IP详细信息
  • search [选项]      - 搜索IP信息
  • list_countries     - 列出所有国家
  • list_threats       - 列出威胁等级分布

📁 数据管理:
  • export <文件>      - 导出数据
  • clean [选项]       - 清理旧数据

🔧 其他:
  • help               - 显示此帮助信息
  • quit/exit          - 退出Shell

🔍 搜索选项:
  --country <代码>     - 按国家代码搜索 (如: US, CN)
  --threat <等级>      - 按威胁等级搜索 (low/medium/high/critical)
  --isp <名称>         - 按ISP名称搜索
  --limit <数量>       - 限制结果数量

🗑️  清理选项:
  --days <天数>        - 保留天数 (默认30天)

📤 导出选项:
  --format <格式>      - 导出格式 (json/csv, 默认json)

💡 示例:
  • search --country US --limit 10
  • detail 8.8.8.8
  • export data.json --format json
  • clean --days 7
        """)

if __name__ == "__main__":
    try:
        DatabaseShell().cmdloop()
    except KeyboardInterrupt:
        print("\n👋 再见!")
    except Exception as e:
        print(f"❌ Shell错误: {e}")