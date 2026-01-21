#!/usr/bin/env python3
"""
项目维护脚本
定期维护项目结构和清理
"""

import os
import shutil
import json
from pathlib import Path
from datetime import datetime, timedelta

class ProjectMaintenance:
    def __init__(self, project_root=None):
        self.project_root = Path(project_root) if project_root else Path(__file__).parent.parent

    def log(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] 🔧 {message}")

    def check_project_structure(self):
        """检查项目结构"""
        self.log("检查项目结构...")

        required_dirs = [
            "src", "utils", "scripts", "config", "tests",
            "data", "logs", "reports", "docs"
        ]

        missing_dirs = []
        for dir_name in required_dirs:
            dir_path = self.project_root / dir_name
            if not dir_path.exists():
                missing_dirs.append(dir_name)
                dir_path.mkdir(exist_ok=True)
                self.log(f"创建缺失目录: {dir_name}")

        if not missing_dirs:
            self.log("项目结构完整")

    def backup_database(self):
        """备份数据库"""
        self.log("备份数据库...")

        db_path = self.project_root / "data" / "ip_database.db"
        if not db_path.exists():
            self.log("数据库文件不存在，跳过备份")
            return

        backup_dir = self.project_root / "data" / "backups"
        backup_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = backup_dir / f"ip_database_backup_{timestamp}.db"

        try:
            shutil.copy2(db_path, backup_file)
            self.log(f"数据库已备份到: {backup_file}")
        except Exception as e:
            self.log(f"数据库备份失败: {e}")

    def clean_old_backups(self, keep_days=30):
        """清理旧备份文件"""
        self.log("清理旧备份文件...")

        backup_dir = self.project_root / "data" / "backups"
        if not backup_dir.exists():
            return

        cutoff_date = datetime.now() - timedelta(days=keep_days)
        deleted_count = 0

        for backup_file in backup_dir.glob("*.db"):
            file_time = datetime.fromtimestamp(backup_file.stat().st_mtime)
            if file_time < cutoff_date:
                try:
                    backup_file.unlink()
                    deleted_count += 1
                    self.log(f"删除旧备份: {backup_file.name}")
                except Exception as e:
                    self.log(f"删除备份失败 {backup_file.name}: {e}")

        if deleted_count == 0:
            self.log(f"没有超过 {keep_days} 天的备份文件")
        else:
            self.log(f"删除了 {deleted_count} 个旧备份文件")

    def rotate_logs(self, max_size_mb=10, max_files=5):
        """日志轮转"""
        self.log("执行日志轮转...")

        log_dir = self.project_root / "logs"
        if not log_dir.exists():
            return

        max_size_bytes = max_size_mb * 1024 * 1024

        for log_file in log_dir.glob("*.log"):
            if log_file.stat().st_size > max_size_bytes:
                # 轮转日志文件
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                rotated_file = log_dir / f"{log_file.stem}_{timestamp}{log_file.suffix}"

                try:
                    shutil.move(log_file, rotated_file)
                    self.log(f"轮转日志文件: {log_file.name} -> {rotated_file.name}")
                except Exception as e:
                    self.log(f"日志轮转失败: {e}")

        # 清理旧的轮转日志
        log_files = sorted(log_dir.glob("*.log*"), key=lambda x: x.stat().st_mtime, reverse=True)
        for old_log in log_files[max_files:]:
            try:
                old_log.unlink()
                self.log(f"删除旧日志: {old_log.name}")
            except Exception as e:
                self.log(f"删除旧日志失败: {e}")

    def update_project_stats(self):
        """更新项目统计信息"""
        self.log("更新项目统计信息...")

        stats = {
            "last_maintenance": datetime.now().isoformat(),
            "project_size": 0,
            "file_count": 0,
            "directory_count": 0
        }

        try:
            for item in self.project_root.rglob("*"):
                if item.is_file():
                    stats["file_count"] += 1
                    stats["project_size"] += item.stat().st_size
                elif item.is_dir():
                    stats["directory_count"] += 1

            stats_file = self.project_root / "project_stats.json"
            with open(stats_file, 'w', encoding='utf-8') as f:
                json.dump(stats, f, indent=2, ensure_ascii=False)

            self.log(f"项目统计: {stats['file_count']} 文件, {stats['directory_count']} 目录")
        except Exception as e:
            self.log(f"更新统计信息失败: {e}")

    def check_dependencies(self):
        """检查依赖项"""
        self.log("检查依赖项...")

        requirements_file = self.project_root / "requirements.txt"
        if not requirements_file.exists():
            self.log("requirements.txt 文件不存在")
            return

        try:
            with open(requirements_file, 'r') as f:
                requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

            import importlib
            missing_deps = []

            for req in requirements:
                package_name = req.split('>=')[0].split('==')[0].replace('-', '_')
                try:
                    importlib.import_module(package_name)
                except ImportError:
                    missing_deps.append(req)

            if missing_deps:
                self.log(f"缺失依赖: {', '.join(missing_deps)}")
                self.log("请运行: pip install -r requirements.txt")
            else:
                self.log("所有依赖项已安装")
        except Exception as e:
            self.log(f"依赖检查失败: {e}")

    def run_maintenance(self):
        """运行完整的维护流程"""
        self.log("开始项目维护...")
        print("=" * 60)

        # 检查项目结构
        self.check_project_structure()

        # 备份数据库
        self.backup_database()

        # 清理旧备份
        self.clean_old_backups()

        # 日志轮转
        self.rotate_logs()

        # 更新统计信息
        self.update_project_stats()

        # 检查依赖
        self.check_dependencies()

        print("=" * 60)
        self.log("项目维护完成!")

def main():
    import argparse

    parser = argparse.ArgumentParser(description="项目维护工具")
    parser.add_argument("--backup", action="store_true", help="仅备份数据库")
    parser.add_argument("--clean", action="store_true", help="仅清理旧文件")
    parser.add_argument("--check", action="store_true", help="仅检查依赖")
    parser.add_argument("--stats", action="store_true", help="仅更新统计信息")
    parser.add_argument("--all", action="store_true", help="执行完整维护")

    args = parser.parse_args()

    maintenance = ProjectMaintenance()

    if args.backup:
        maintenance.backup_database()
    elif args.clean:
        maintenance.clean_old_backups()
        maintenance.rotate_logs()
    elif args.check:
        maintenance.check_dependencies()
    elif args.stats:
        maintenance.update_project_stats()
    elif args.all:
        maintenance.run_maintenance()
    else:
        # 默认执行完整维护
        maintenance.run_maintenance()

if __name__ == "__main__":
    main()