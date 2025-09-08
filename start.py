#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一键启动脚本
自动连接并启动tile explorer应用
"""

import subprocess
import sys
from pathlib import Path

def run_command(command):
    """运行命令"""
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=10)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def main():
    print("🚀 一键启动tile explorer应用")
    print("=" * 40)
    
    adb_path = Path.cwd() / "platform-tools" / "adb"
    
    # 1. 重启adb服务
    print("🔄 重启ADB服务...")
    run_command(f'"{adb_path}" kill-server')
    run_command(f'"{adb_path}" start-server')
    
    # 2. 连接Mumu模拟器
    print("🔗 连接Mumu模拟器...")
    success, stdout, stderr = run_command(f'"{adb_path}" connect localhost:5555')
    if success and "connected" in stdout.lower():
        print("✅ 连接成功")
    else:
        print("❌ 连接失败，请确保Mumu模拟器已启动并启用ADB调试")
        sys.exit(1)
    
    # 3. 启动应用
    print("📱 启动tile explorer应用...")
    success, stdout, stderr = run_command(f'"{adb_path}" -s localhost:5555 shell am start -n com.oakever.tiletrip/com.meevii.soniclib.MainActivity')
    
    if success:
        print("🎉 tile explorer应用启动成功！")
    else:
        print(f"❌ 启动失败: {stderr}")

if __name__ == "__main__":
    main()
