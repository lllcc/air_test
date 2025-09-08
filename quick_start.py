#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速启动tile explorer应用
支持多设备检测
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

def get_devices():
    """获取所有连接的设备"""
    adb_path = Path.cwd() / "platform-tools" / "adb"
    success, stdout, stderr = run_command(f'"{adb_path}" devices')
    
    if success:
        lines = stdout.strip().split('\n')[1:]
        devices = []
        for line in lines:
            if line.strip() and 'device' in line:
                device_id = line.split()[0]
                devices.append(device_id)
        return devices
    return []

def find_mumu_device(devices):
    """找到Mumu模拟器设备"""
    # 优先选择localhost:5555
    for device in devices:
        if 'localhost:5555' in device:
            return device
    
    # 其次选择emulator-5554
    for device in devices:
        if 'emulator-5554' in device:
            return device
    
    # 返回第一个设备
    return devices[0] if devices else None

def main():
    print("🚀 快速启动tile explorer应用...")
    
    # 检查adb工具
    adb_path = Path.cwd() / "platform-tools" / "adb"
    if not adb_path.exists():
        print("❌ 未找到adb工具，请先运行完整版程序下载工具")
        sys.exit(1)
    
    # 获取设备列表
    devices = get_devices()
    if not devices:
        print("❌ 未检测到连接的设备")
        print("请确保Mumu模拟器已启动并启用ADB调试")
        sys.exit(1)
    
    # 选择设备
    device_id = find_mumu_device(devices)
    if not device_id:
        print("❌ 未找到合适的设备")
        sys.exit(1)
    
    print(f"📱 使用设备: {device_id}")
    
    # 启动应用
    command = f'"{adb_path}" -s {device_id} shell am start -n com.oakever.tiletrip/com.meevii.soniclib.MainActivity'
    success, stdout, stderr = run_command(command)
    
    if success:
        if "Warning: Activity not started" in stdout:
            print("✅ tile explorer应用已在运行，已切换到前台！")
        else:
            print("✅ tile explorer应用启动成功！")
    else:
        print(f"❌ 启动失败: {stderr}")
        sys.exit(1)

if __name__ == "__main__":
    main()
