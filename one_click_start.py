#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一键启动脚本
自动处理所有启动问题
"""

import subprocess
import time
import os
from pathlib import Path

class OneClickStarter:
    def __init__(self):
        self.work_dir = Path.cwd()
        self.platform_tools_dir = self.work_dir / "platform-tools"
        self.adb_path = self.platform_tools_dir / "adb"
    
    def print_status(self, message):
        print(f"[INFO] {message}")
    
    def print_success(self, message):
        print(f"[SUCCESS] {message}")
    
    def print_error(self, message):
        print(f"[ERROR] {message}")
    
    def print_warning(self, message):
        print(f"[WARNING] {message}")
    
    def run_command(self, command, timeout=10):
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=timeout)
            return result.returncode == 0, result.stdout, result.stderr
        except Exception as e:
            return False, "", str(e)
    
    def check_mumu_running(self):
        """检查Mumu是否运行"""
        success, stdout, stderr = self.run_command("ps aux | grep -i mumu | grep -v grep")
        return success and stdout.strip()
    
    def start_mumu_automatically(self):
        """尝试自动启动Mumu"""
        self.print_status("尝试自动启动Mumu模拟器...")
        
        # 尝试启动Mumu应用
        mumu_paths = [
            "/Applications/MuMuPlayer.app",
            "/Applications/MuMu.app"
        ]
        
        for path in mumu_paths:
            if os.path.exists(path):
                self.print_status(f"找到Mumu应用: {path}")
                success, stdout, stderr = self.run_command(f'open "{path}"')
                if success:
                    self.print_success("Mumu模拟器启动命令已发送")
                    return True
        
        self.print_warning("未找到Mumu应用，请手动启动")
        return False
    
    def wait_for_mumu_start(self, timeout=60):
        """等待Mumu启动"""
        self.print_status(f"等待Mumu模拟器启动... (最多等待{timeout}秒)")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self.check_mumu_running():
                self.print_success("Mumu模拟器已启动")
                return True
            time.sleep(3)
        
        self.print_error("等待超时，Mumu模拟器未启动")
        return False
    
    def setup_adb_connection(self):
        """设置ADB连接"""
        self.print_status("设置ADB连接...")
        
        # 重启adb服务
        self.run_command(f'"{self.adb_path}" kill-server')
        time.sleep(2)
        self.run_command(f'"{self.adb_path}" start-server')
        time.sleep(2)
        
        # 尝试连接
        success, stdout, stderr = self.run_command(f'"{self.adb_path}" connect localhost:5555')
        if success and "connected" in stdout.lower():
            self.print_success("成功连接到Mumu模拟器")
            return True
        else:
            self.print_status(f"连接结果: {stdout.strip()}")
            return False
    
    def check_devices(self):
        """检查设备"""
        success, stdout, stderr = self.run_command(f'"{self.adb_path}" devices')
        if success:
            lines = stdout.strip().split('\n')[1:]
            devices = [line for line in lines if line.strip() and 'device' in line]
            if devices:
                self.print_success(f"检测到 {len(devices)} 个设备")
                for device in devices:
                    print(f"  {device}")
                return True
        return False
    
    def launch_tile_explorer(self):
        """启动tile explorer应用"""
        self.print_status("启动tile explorer应用...")
        
        command = f'"{self.adb_path}" shell am start -n com.oakever.tiletrip/com.meevii.soniclib.MainActivity'
        success, stdout, stderr = self.run_command(command)
        
        if success:
            if "Warning: Activity not started" in stdout:
                self.print_success("应用已在运行，已切换到前台")
            else:
                self.print_success("应用启动成功")
            return True
        else:
            self.print_error(f"启动应用失败: {stderr}")
            return False
    
    def run(self):
        """运行一键启动流程"""
        print("🚀 一键启动Mumu模拟器和tile explorer应用")
        print("=" * 60)
        
        # 1. 检查Mumu是否运行
        if not self.check_mumu_running():
            self.print_warning("Mumu模拟器未运行")
            
            # 尝试自动启动
            if self.start_mumu_automatically():
                # 等待启动
                if not self.wait_for_mumu_start():
                    self.print_error("Mumu模拟器启动失败")
                    self.print_status("请手动启动Mumu模拟器，然后重新运行此脚本")
                    return False
            else:
                self.print_error("无法自动启动Mumu模拟器")
                self.print_status("请手动启动Mumu模拟器，然后重新运行此脚本")
                return False
        else:
            self.print_success("Mumu模拟器正在运行")
        
        # 2. 等待模拟器完全加载
        self.print_status("等待模拟器完全加载...")
        time.sleep(10)
        
        # 3. 设置ADB连接
        if not self.setup_adb_connection():
            self.print_warning("ADB连接失败")
            self.print_status("请确保在Mumu模拟器中启用了ADB调试")
            self.print_status("设置路径: 右上角设置 → 开发者 → 优先使用默认ADB端口(5555)")
            return False
        
        # 4. 检查设备
        if not self.check_devices():
            self.print_error("未检测到设备")
            return False
        
        # 5. 启动应用
        if self.launch_tile_explorer():
            print("\n🎉 任务完成！tile explorer应用已启动")
            return True
        else:
            print("\n❌ 应用启动失败")
            return False

def main():
    starter = OneClickStarter()
    success = starter.run()
    
    if not success:
        print("\n💡 故障排除建议:")
        print("1. 确保Mumu模拟器已启动")
        print("2. 在模拟器中启用ADB调试:")
        print("   - 右上角设置 → 开发者")
        print("   - 勾选'优先使用默认ADB端口(5555)'")
        print("3. 重启Mumu模拟器")
        print("4. 重新运行: python3 one_click_start.py")

if __name__ == "__main__":
    main()
