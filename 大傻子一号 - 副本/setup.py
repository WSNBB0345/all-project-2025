#!/usr/bin/env python3
"""
IP追踪工具安装脚本
"""

import subprocess
import sys
import os

def install_requirements():
    """安装依赖包"""
    try:
        print("正在安装依赖包...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ 依赖包安装完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 依赖包安装失败: {e}")
        return False

def check_system_requirements():
    """检查系统要求"""
    print("检查系统要求...")

    # 检查Python版本
    if sys.version_info < (3, 7):
        print("❌ 需要Python 3.7或更高版本")
        return False
    else:
        print(f"✅ Python版本: {sys.version}")

    # 检查whois命令
    try:
        subprocess.run(['whois', '--help'], capture_output=True, timeout=5)
        print("✅ whois命令可用")
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("⚠️  whois命令不可用，将使用备用API")

    return True

def main():
    """主安装流程"""
    print("=== IP追踪工具安装程序 ===\n")

    if not check_system_requirements():
        print("\n❌ 系统要求检查失败")
        return

    if not install_requirements():
        print("\n❌ 安装失败")
        return

    print("\n✅ 安装完成！")
    print("\n使用方法:")
    print("python ip_tracker.py")

if __name__ == "__main__":
    main()