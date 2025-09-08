#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终版Mumu模拟器控制器
支持多平台、配置化、更好的错误处理
"""

import os
import sys
import subprocess
import urllib.request
import zipfile
import shutil
import time
import platform
import json
from pathlib import Path

class MumuControllerFinal:
    def __init__(self, config_file="config.json"):
        self.work_dir = Path.cwd()
        self.config_file = self.work_dir / config_file
        self.platform_tools_dir = self.work_dir / "platform-tools"
        self.adb_path = self.platform_tools_dir / "adb"
        if platform.system() == "Windows":
            self.adb_path = self.platform_tools_dir / "adb.exe"
        
        self.zip_file = self.work_dir / "platform-tools-latest.zip"
        self.load_config()
        
    def load_config(self):
        """加载配置文件"""
        default_config = {
            "tile_explorer_package": "com.oakever.tiletrip",
            "main_activity": "com.meevii.soniclib.MainActivity",
            "retry_count": 3,
            "retry_delay": 3,
            "timeout": 30,
            "platform_urls": {
                "Darwin": "https://dl.google.com/android/repository/platform-tools-latest-darwin.zip",
                "Windows": "https://dl.google.com/android/repository/platform-tools-latest-windows.zip",
                "Linux": "https://dl.google.com/android/repository/platform-tools-latest-linux.zip"
            }
        }
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = {**default_config, **json.load(f)}
            except Exception as e:
                self.print_warning(f"配置文件加载失败，使用默认配置: {e}")
                self.config = default_config
        else:
            self.config = default_config
            self.save_config()
            
        self.tile_explorer_package = self.config["tile_explorer_package"]
        self.main_activity = self.config["main_activity"]
        
    def save_config(self):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.print_warning(f"配置文件保存失败: {e}")
        
    def print_status(self, message):
        """打印状态信息"""
        print(f"[INFO] {message}")
        
    def print_error(self, message):
        """打印错误信息"""
        print(f"[ERROR] {message}")
        
    def print_success(self, message):
        """打印成功信息"""
        print(f"[SUCCESS] {message}")
        
    def print_warning(self, message):
        """打印警告信息"""
        print(f"[WARNING] {message}")
        
    def run_command(self, command, shell=True, timeout=None):
        """运行命令并返回结果"""
        if timeout is None:
            timeout = self.config["timeout"]
            
        try:
            result = subprocess.run(
                command, 
                shell=shell, 
                capture_output=True, 
                text=True, 
                timeout=timeout
            )
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "命令执行超时"
        except Exception as e:
            return False, "", str(e)
            
    def download_platform_tools(self):
        """下载Android SDK Platform Tools"""
        self.print_status("正在下载Android SDK Platform Tools...")
        
        system = platform.system()
        if system not in self.config["platform_urls"]:
            self.print_error(f"不支持的操作系统: {system}")
            return False
            
        url = self.config["platform_urls"][system]
        
        try:
            self.print_status(f"从 {url} 下载...")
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
        """检查设备连接，支持重试"""
        retry_count = self.config["retry_count"]
        retry_delay = self.config["retry_delay"]
        
        for attempt in range(retry_count):
            self.print_status(f"检查设备连接... (尝试 {attempt + 1}/{retry_count})")
            
            success, stdout, stderr = self.run_command(f'"{self.adb_path}" devices')
            if not success:
                self.print_error(f"adb devices命令失败: {stderr}")
                if attempt < retry_count - 1:
                    time.sleep(2)
                    continue
                return False
                
            # 检查是否有设备连接
            lines = stdout.strip().split('\n')[1:]  # 跳过第一行标题
            devices = [line for line in lines if line.strip() and 'device' in line]
            
            if devices:
                self.print_success(f"检测到 {len(devices)} 个设备")
                for device in devices:
                    self.print_status(f"设备: {device}")
                return True
            else:
                self.print_warning("未检测到连接的设备")
                if attempt < retry_count - 1:
                    self.print_status(f"等待设备连接... ({retry_delay}秒)")
                    time.sleep(retry_delay)
                    continue
                else:
                    self.print_error("多次尝试后仍未检测到设备")
                    self.print_status("请确保:")
                    self.print_status("1. Mumu模拟器已启动")
                    self.print_status("2. 模拟器已完全加载")
                    self.print_status("3. 模拟器设置中已启用USB调试")
                    return False
        
        return False
        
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
            self.print_status("请确保tile explorer应用已安装在模拟器中")
            self.print_status(f"当前查找的包名: {self.tile_explorer_package}")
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
        self.print_status("开始最终版Mumu模拟器控制流程...")
        self.print_status(f"当前系统: {platform.system()} {platform.release()}")
        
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
            
        # 2. 检查设备连接（支持重试）
        if not self.check_device_connection():
            return False
            
        # 3. 查找tile explorer应用
        if not self.find_tile_explorer():
            return False
            
        # 4. 启动应用
        if not self.launch_tile_explorer():
            return False
            
        # 5. 验证应用运行状态
        if not self.verify_app_running():
            return False
            
        self.print_success("所有操作完成！tile explorer应用已成功启动")
        return True

def main():
    """主函数"""
    print("=" * 60)
    print("最终版Mumu模拟器控制器")
    print("支持多平台、配置化、更好的错误处理")
    print("=" * 60)
    
    controller = MumuControllerFinal()
    
    try:
        success = controller.run()
        if success:
            print("\n🎉 任务完成！tile explorer应用已在mumu模拟器中启动")
        else:
            print("\n❌ 任务失败，请检查错误信息")
            print("\n💡 故障排除建议:")
            print("1. 确保Mumu模拟器已启动并完全加载")
            print("2. 检查模拟器设置中的USB调试选项")
            print("3. 尝试重启模拟器")
            print("4. 检查防火墙设置是否阻止了adb连接")
            print("5. 检查config.json配置文件中的包名设置")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n用户中断操作")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 发生未预期的错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
