#!/usr/bin/env python3
"""
项目清理脚本
自动清理项目中的垃圾文件和临时文件
"""

import os
import shutil
import glob
from pathlib import Path
import argparse

class ProjectCleaner:
    def __init__(self, project_root=None):
        self.project_root = Path(project_root) if project_root else Path(__file__).parent.parent
        self.cleaned_count = 0
        self.cleaned_size = 0

    def log(self, message):
        print(f"🧹 {message}")

    def remove_file(self, file_path):
        """删除单个文件"""
        try:
            file_path = Path(file_path)
            if file_path.exists():
                size = file_path.stat().st_size
                file_path.unlink()
                self.cleaned_count += 1
                self.cleaned_size += size
                return True
        except Exception as e:
            print(f"❌ 删除文件失败 {file_path}: {e}")
        return False

    def remove_directory(self, dir_path):
        """删除目录"""
        try:
            dir_path = Path(dir_path)
            if dir_path.exists() and dir_path.is_dir():
                shutil.rmtree(dir_path)
                self.log(f"删除目录: {dir_path}")
                return True
        except Exception as e:
            print(f"❌ 删除目录失败 {dir_path}: {e}")
        return False

    def clean_python_cache(self):
        """清理Python缓存文件"""
        self.log("清理Python缓存文件...")

        # 删除 __pycache__ 目录
        pycache_dirs = list(self.project_root.rglob("__pycache__"))
        for pycache_dir in pycache_dirs:
            if self.remove_directory(pycache_dir):
                self.log(f"删除缓存目录: {pycache_dir}")

        # 删除 .pyc 文件
        pyc_files = list(self.project_root.rglob("*.pyc"))
        for pyc_file in pyc_files:
            if self.remove_file(pyc_file):
                self.log(f"删除字节码文件: {pyc_file}")

        # 删除 .pyo 文件
        pyo_files = list(self.project_root.rglob("*.pyo"))
        for pyo_file in pyo_files:
            if self.remove_file(pyo_file):
                self.log(f"删除优化文件: {pyo_file}")

    def clean_temp_files(self):
        """清理临时文件"""
        self.log("清理临时文件...")

        temp_patterns = [
            "*.tmp", "*.temp", "*.bak", "*.backup", "*~",
            "*.swp", "*.swo", ".DS_Store", "Thumbs.db"
        ]

        for pattern in temp_patterns:
            files = list(self.project_root.rglob(pattern))
            for file_path in files:
                if self.remove_file(file_path):
                    self.log(f"删除临时文件: {file_path}")

    def clean_test_files(self):
        """清理根目录下的测试文件"""
        self.log("清理根目录测试文件...")

        test_patterns = [
            "test_*.py", "demo_*.py", "*_fix*.py",
            "*_ascii*.py", "*_minimal*.py", "*_windows.py"
        ]

        for pattern in test_patterns:
            files = list(self.project_root.glob(pattern))
            for file_path in files:
                if self.remove_file(file_path):
                    self.log(f"删除临时测试文件: {file_path}")

    def clean_build_artifacts(self):
        """清理构建产物"""
        self.log("清理构建产物...")

        build_dirs = ["build", "dist", "*.egg-info"]
        for pattern in build_dirs:
            dirs = list(self.project_root.glob(pattern))
            for dir_path in dirs:
                if self.remove_directory(dir_path):
                    self.log(f"删除构建目录: {dir_path}")

    def clean_coverage_files(self):
        """清理测试覆盖率文件"""
        self.log("清理覆盖率文件...")

        coverage_patterns = [".coverage", "htmlcov", ".pytest_cache", ".hypothesis"]
        for pattern in coverage_patterns:
            path = self.project_root / pattern
            if path.exists():
                if path.is_dir():
                    self.remove_directory(path)
                else:
                    self.remove_file(path)

    def clean_log_files(self, keep_recent=5):
        """清理日志文件，保留最近的几个"""
        self.log("清理日志文件...")

        log_dir = self.project_root / "logs"
        if not log_dir.exists():
            return

        log_files = sorted(log_dir.glob("*.log"), key=lambda x: x.stat().st_mtime, reverse=True)

        # 保留最近的几个日志文件
        for log_file in log_files[keep_recent:]:
            if self.remove_file(log_file):
                self.log(f"删除旧日志文件: {log_file}")

    def clean_old_reports(self, keep_recent=10):
        """清理旧报告文件"""
        self.log("清理旧报告文件...")

        reports_dir = self.project_root / "reports"
        if not reports_dir.exists():
            return

        report_files = sorted(reports_dir.rglob("*"), key=lambda x: x.stat().st_mtime, reverse=True)

        # 保留最近的几个报告文件
        for report_file in report_files[keep_recent:]:
            if report_file.is_file():
                if self.remove_file(report_file):
                    self.log(f"删除旧报告: {report_file}")

    def format_size(self, size_bytes):
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"

    def run_cleanup(self, options=None):
        """执行清理"""
        print("🚀 开始项目清理...")
        print(f"📁 项目目录: {self.project_root}")
        print("=" * 50)

        if options is None:
            options = {
                'cache': True,
                'temp': True,
                'test': True,
                'build': True,
                'coverage': True,
                'logs': True,
                'reports': True
            }

        if options.get('cache', True):
            self.clean_python_cache()

        if options.get('temp', True):
            self.clean_temp_files()

        if options.get('test', True):
            self.clean_test_files()

        if options.get('build', True):
            self.clean_build_artifacts()

        if options.get('coverage', True):
            self.clean_coverage_files()

        if options.get('logs', True):
            self.clean_log_files()

        if options.get('reports', True):
            self.clean_old_reports()

        print("=" * 50)
        print(f"✅ 清理完成!")
        print(f"📊 删除文件数: {self.cleaned_count}")
        print(f"💾 释放空间: {self.format_size(self.cleaned_size)}")

def main():
    parser = argparse.ArgumentParser(description="项目清理工具")
    parser.add_argument("--cache", action="store_true", help="清理Python缓存")
    parser.add_argument("--temp", action="store_true", help="清理临时文件")
    parser.add_argument("--test", action="store_true", help="清理测试文件")
    parser.add_argument("--build", action="store_true", help="清理构建产物")
    parser.add_argument("--coverage", action="store_true", help="清理覆盖率文件")
    parser.add_argument("--logs", action="store_true", help="清理日志文件")
    parser.add_argument("--reports", action="store_true", help="清理报告文件")
    parser.add_argument("--all", action="store_true", help="清理所有内容")
    parser.add_argument("--dry-run", action="store_true", help="仅显示将要清理的文件")

    args = parser.parse_args()

    if args.all:
        options = {
            'cache': True, 'temp': True, 'test': True,
            'build': True, 'coverage': True, 'logs': True, 'reports': True
        }
    else:
        options = {
            'cache': args.cache,
            'temp': args.temp,
            'test': args.test,
            'build': args.build,
            'coverage': args.coverage,
            'logs': args.logs,
            'reports': args.reports
        }

    # 如果没有指定任何选项，默认全部清理
    if not any(options.values()):
        options = {k: True for k in options.keys()}

    cleaner = ProjectCleaner()

    if args.dry_run:
        print("🔍 预览模式 - 将要清理的文件:")
        # 实现预览逻辑
    else:
        cleaner.run_cleanup(options)

if __name__ == "__main__":
    main()