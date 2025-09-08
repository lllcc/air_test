#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mumu模拟器控制器
自动下载adb工具并启动tile explorer应用
"""

import os
import sys
import subprocess
import urllib.request
import zipfile
import shutil
from pathlib import Path

class MumuController:
    def __init__(self):
        self.work_dir = Path.cwd()
        self.platform_tools_dir = self.work_dir / "platform-tools"
        self.adb_path = self.platform_tools_dir / "adb"
        self.zip_file = self.work_dir / "platform-tools-latest-darwin.zip"
        self.tile_explorer_package = "com.oakever.tiletrip"
        self.main_activity = "com.meevii.soniclib.MainActivity"
        
    def print_status(self, message):
        """打印状态信息"""
        print(f"[INFO] {message}")
        
    def print_error(self, message):
        """打印错误信息"""
        print(f"[ERROR] {message}")
        
    def print_success(self, message):
        """打印成功信息"""
        print(f"[SUCCESS] {message}")
        
    def run_command(self, command, shell=True):
        """运行命令并返回结果"""
        try:
            result = subprocess.run(
                command, 
                shell=shell, 
                capture_output=True, 
                text=True, 
                timeout=30
            )
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "命令执行超时"
        except Exception as e:
            return False, "", str(e)
            
    def download_platform_tools(self):
        """下载Android SDK Platform Tools"""
        self.print_status("正在下载Android SDK Platform Tools...")
        
        url = "https://dl.google.com/android/repository/platform-tools-latest-darwin.zip"
        
        try:
            urllib.request.urlretrieve(url, self.zip_file)
            self.print_success("下载完成")
            return True
        except Exception as e:
            self.print_error(f"下载失败: {e}")
            return False
            
    def extract_platform_tools(self):
        """解压Platform Tools"""
        self.print_status("正在解压Platform Tools...")
        
        try:
            with zipfile.ZipFile(self.zip_file, 'r') as zip_ref:
                zip_ref.extractall(self.work_dir)
            self.print_success("解压完成")
            return True
        except Exception as e:
            self.print_error(f"解压失败: {e}")
            return False
            
    def cleanup_files(self):
        """清理临时文件"""
        try:
            if self.zip_file.exists():
                self.zip_file.unlink()
                self.print_status("已清理临时文件")
        except Exception as e:
            self.print_error(f"清理文件失败: {e}")
            
    def check_adb_available(self):
        """检查adb是否可用"""
        if not self.adb_path.exists():
            return False
            
        success, stdout, stderr = self.run_command(f'"{self.adb_path}" version')
        return success
        
    def check_device_connection(self):
        """检查设备连接"""
        self.print_status("检查设备连接...")
        
        success, stdout, stderr = self.run_command(f'"{self.adb_path}" devices')
        if not success:
            self.print_error(f"adb devices命令失败: {stderr}")
            return False
            
        # 检查是否有设备连接
        lines = stdout.strip().split('\n')[1:]  # 跳过第一行标题
        devices = [line for line in lines if line.strip() and 'device' in line]
        
        if not devices:
            self.print_error("未检测到连接的设备")
            return False
            
        self.print_success(f"检测到 {len(devices)} 个设备")
        for device in devices:
            self.print_status(f"设备: {device}")
        return True
        
    def find_tile_explorer(self):
        """查找tile explorer应用"""
        self.print_status("查找tile explorer应用...")
        
        success, stdout, stderr = self.run_command(
            f'"{self.adb_path}" shell pm list packages | grep -i tile'
        )
        
        if not success:
            self.print_error(f"查找应用失败: {stderr}")
            return False
            
        if self.tile_explorer_package in stdout:
            self.print_success(f"找到tile explorer应用: {self.tile_explorer_package}")
            return True
        else:
            self.print_error("未找到tile explorer应用")
            return False
            
    def get_app_activities(self):
        """获取应用的活动组件"""
        self.print_status("获取应用活动组件...")
        
        success, stdout, stderr = self.run_command(
            f'"{self.adb_path}" shell dumpsys package {self.tile_explorer_package} | grep -A 5 -B 5 "Activity"'
        )
        
        if success:
            self.print_status("应用活动组件信息:")
            print(stdout)
            return True
        else:
            self.print_error(f"获取活动组件失败: {stderr}")
            return False
            
    def launch_tile_explorer(self):
        """启动tile explorer应用"""
        self.print_status("启动tile explorer应用...")
        
        command = f'"{self.adb_path}" shell am start -n {self.tile_explorer_package}/{self.main_activity}'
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
            
    def verify_app_running(self):
        """验证应用是否正在运行"""
        self.print_status("验证应用运行状态...")
        
        success, stdout, stderr = self.run_command(
            f'"{self.adb_path}" shell dumpsys activity activities | grep -A 3 -B 3 "{self.tile_explorer_package}"'
        )
        
        if success and self.tile_explorer_package in stdout:
            self.print_success("应用正在前台运行")
            return True
        else:
            self.print_error("应用未在运行")
            return False
            
    def run(self):
        """主运行流程"""
        self.print_status("开始Mumu模拟器控制流程...")
        
        # 1. 检查adb是否已存在
        if not self.check_adb_available():
            self.print_status("adb工具不存在，开始下载...")
            
            # 下载Platform Tools
            if not self.download_platform_tools():
                return False
                
            # 解压
            if not self.extract_platform_tools():
                return False
                
            # 清理临时文件
            self.cleanup_files()
            
            # 再次检查adb
            if not self.check_adb_available():
                self.print_error("adb工具安装失败")
                return False
        else:
            self.print_success("adb工具已存在")
            
        # 2. 检查设备连接
        if not self.check_device_connection():
            return False
            
        # 3. 查找tile explorer应用
        if not self.find_tile_explorer():
            return False
            
        # 4. 获取应用活动组件（可选，用于调试）
        self.get_app_activities()
        
        # 5. 启动应用
        if not self.launch_tile_explorer():
            return False
            
        # 6. 验证应用运行状态
        if not self.verify_app_running():
            return False
            
        self.print_success("所有操作完成！tile explorer应用已成功启动")
        return True

def main():
    """主函数"""
    print("=" * 50)
    print("Mumu模拟器控制器")
    print("自动启动tile explorer应用")
    print("=" * 50)
    
    controller = MumuController()
    
    try:
        success = controller.run()
        if success:
            print("\n🎉 任务完成！tile explorer应用已在mumu模拟器中启动")
        else:
            print("\n❌ 任务失败，请检查错误信息")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n用户中断操作")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 发生未预期的错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
