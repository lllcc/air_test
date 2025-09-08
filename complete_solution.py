#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整解决方案
处理Mumu模拟器连接的所有可能问题
"""

import subprocess
import time
import os
from pathlib import Path

class CompleteSolution:
    def __init__(self):
        self.work_dir = Path.cwd()
        self.platform_tools_dir = self.work_dir / "platform-tools"
        self.adb_path = self.platform_tools_dir / "adb"
    
    def print_section(self, title):
        print(f"\n{'='*60}")
        print(f"🔧 {title}")
        print(f"{'='*60}")
    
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
        self.print_section("检查Mumu模拟器状态")
        
        success, stdout, stderr = self.run_command("ps aux | grep -i mumu | grep -v grep")
        if success and stdout.strip():
            self.print_success("Mumu模拟器正在运行")
            lines = stdout.strip().split('\n')
            for line in lines:
                if line.strip():
                    print(f"  进程: {line.strip()}")
            return True
        else:
            self.print_error("Mumu模拟器未运行")
            self.print_status("请启动Mumu模拟器应用")
            return False
    
    def check_adb_ports(self):
        """检查adb端口"""
        self.print_section("检查ADB端口状态")
        
        ports = [5037, 5554, 5555, 5556, 5557, 5558]
        found_ports = []
        
        for port in ports:
            success, stdout, stderr = self.run_command(f"lsof -i :{port}")
            if success and stdout.strip():
                self.print_success(f"端口 {port} 被占用:")
                print(f"  {stdout.strip()}")
                found_ports.append(port)
            else:
                self.print_status(f"端口 {port} 未被占用")
        
        return found_ports
    
    def restart_adb_service(self):
        """重启adb服务"""
        self.print_section("重启ADB服务")
        
        # 停止所有adb进程
        self.print_status("停止所有adb进程...")
        self.run_command("pkill -f adb")
        time.sleep(3)
        
        # 启动adb服务器
        self.print_status("启动adb服务器...")
        success, stdout, stderr = self.run_command(f'"{self.adb_path}" start-server')
        if success:
            self.print_success("adb服务器启动成功")
            return True
        else:
            self.print_error(f"adb服务器启动失败: {stderr}")
            return False
    
    def try_connect_ports(self):
        """尝试连接所有可能的端口"""
        self.print_section("尝试连接Mumu模拟器")
        
        ports = [5555, 5554, 5556, 5557, 5558]
        connected = False
        
        for port in ports:
            self.print_status(f"尝试连接端口 {port}...")
            success, stdout, stderr = self.run_command(f'"{self.adb_path}" connect localhost:{port}')
            
            if success:
                if "connected" in stdout.lower():
                    self.print_success(f"成功连接到端口 {port}")
                    connected = True
                    break
                else:
                    self.print_status(f"端口 {port} 连接结果: {stdout.strip()}")
            else:
                self.print_status(f"端口 {port} 连接失败: {stderr.strip()}")
        
        return connected
    
    def check_devices(self):
        """检查设备状态"""
        self.print_section("检查设备连接状态")
        
        success, stdout, stderr = self.run_command(f'"{self.adb_path}" devices')
        if success:
            lines = stdout.strip().split('\n')[1:]
            devices = []
            for line in lines:
                if line.strip():
                    parts = line.split()
                    if len(parts) >= 2:
                        device_id = parts[0]
                        status = parts[1]
                        devices.append((device_id, status))
                        print(f"  设备: {device_id} - 状态: {status}")
            
            return devices
        else:
            self.print_error(f"检查设备失败: {stderr}")
            return []
    
    def wait_for_device_ready(self, timeout=30):
        """等待设备就绪"""
        self.print_status(f"等待设备就绪... (最多等待{timeout}秒)")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            devices = self.check_devices()
            
            for device_id, status in devices:
                if status == "device":
                    self.print_success(f"设备 {device_id} 已就绪")
                    return device_id
            
            time.sleep(3)
        
        self.print_error("等待超时，设备未就绪")
        return None
    
    def launch_tile_explorer(self, device_id):
        """启动tile explorer应用"""
        self.print_section("启动tile explorer应用")
        
        command = f'"{self.adb_path}" -s {device_id} shell am start -n com.oakever.tiletrip/com.meevii.soniclib.MainActivity'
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
    
    def provide_manual_steps(self):
        """提供手动操作步骤"""
        self.print_section("手动操作步骤")
        
        print("如果自动连接失败，请按照以下步骤手动操作:")
        print()
        print("1. 在Mumu模拟器中启用USB调试:")
        print("   - 打开设置 → 关于手机")
        print("   - 连续点击'版本号'7次")
        print("   - 返回设置 → 开发者选项")
        print("   - 启用'USB调试'")
        print()
        print("2. 重启Mumu模拟器:")
        print("   - 完全关闭模拟器")
        print("   - 重新启动模拟器")
        print("   - 等待完全加载")
        print()
        print("3. 重新运行此脚本:")
        print("   python3 complete_solution.py")
    
    def run(self):
        """运行完整解决方案"""
        print("🚀 Mumu模拟器完整解决方案")
        print("=" * 60)
        
        # 1. 检查Mumu是否运行
        if not self.check_mumu_running():
            return False
        
        # 2. 检查adb端口
        found_ports = self.check_adb_ports()
        
        # 3. 重启adb服务
        if not self.restart_adb_service():
            return False
        
        # 4. 尝试连接端口
        if not self.try_connect_ports():
            self.print_warning("自动连接失败")
            self.provide_manual_steps()
            return False
        
        # 5. 等待设备就绪
        device_id = self.wait_for_device_ready()
        if not device_id:
            self.print_warning("设备未就绪")
            self.provide_manual_steps()
            return False
        
        # 6. 启动应用
        if self.launch_tile_explorer(device_id):
            print("\n🎉 任务完成！tile explorer应用已启动")
            return True
        else:
            print("\n❌ 应用启动失败")
            return False

def main():
    solution = CompleteSolution()
    success = solution.run()
    
    if not success:
        print("\n💡 建议:")
        print("1. 确保Mumu模拟器已启动")
        print("2. 在模拟器中启用USB调试")
        print("3. 重启模拟器后重试")

if __name__ == "__main__":
    main()
