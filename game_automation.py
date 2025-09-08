#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tile Explorer 游戏自动化脚本
自动玩游戏并过关
"""

import subprocess
import time
import random
from pathlib import Path

class TileExplorerBot:
    def __init__(self):
        self.work_dir = Path.cwd()
        self.platform_tools_dir = self.work_dir / "platform-tools"
        self.adb_path = self.platform_tools_dir / "adb"
        self.device_id = "localhost:5555"
        self.screen_width = 1440  # Mumu模拟器默认分辨率
        self.screen_height = 2560
        
    def print_status(self, message):
        print(f"[INFO] {message}")
        
    def print_success(self, message):
        print(f"[SUCCESS] {message}")
        
    def print_error(self, message):
        print(f"[ERROR] {message}")
        
    def run_command(self, command, timeout=10):
        """运行adb命令"""
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=timeout)
            return result.returncode == 0, result.stdout, result.stderr
        except Exception as e:
            return False, "", str(e)
    
    def tap(self, x, y):
        """点击屏幕坐标"""
        command = f'"{self.adb_path}" -s {self.device_id} shell input tap {x} {y}'
        success, stdout, stderr = self.run_command(command)
        if success:
            self.print_status(f"点击坐标: ({x}, {y})")
        else:
            self.print_error(f"点击失败: {stderr}")
        return success
    
    def swipe(self, x1, y1, x2, y2, duration=300):
        """滑动屏幕"""
        command = f'"{self.adb_path}" -s {self.device_id} shell input swipe {x1} {y1} {x2} {y2} {duration}'
        success, stdout, stderr = self.run_command(command)
        if success:
            self.print_status(f"滑动: ({x1},{y1}) -> ({x2},{y2})")
        else:
            self.print_error(f"滑动失败: {stderr}")
        return success
    
    def get_screenshot(self):
        """获取屏幕截图"""
        screenshot_path = self.work_dir / "screenshot.png"
        command = f'"{self.adb_path}" -s {self.device_id} shell screencap -p > "{screenshot_path}"'
        success, stdout, stderr = self.run_command(command)
        if success:
            self.print_status("截图已保存")
            return screenshot_path
        else:
            self.print_error(f"截图失败: {stderr}")
            return None
    
    def wait(self, seconds):
        """等待指定时间"""
        self.print_status(f"等待 {seconds} 秒...")
        time.sleep(seconds)
    
    def detect_game_state(self):
        """检测游戏状态"""
        # 这里可以添加图像识别逻辑来检测游戏状态
        # 暂时返回基本状态
        return "playing"
    
    def find_tiles(self):
        """查找可移动的方块"""
        # 这里可以添加图像识别逻辑来找到方块
        # 暂时返回模拟的方块位置
        tiles = [
            {"x": 720, "y": 1280, "type": "movable"},
            {"x": 360, "y": 1280, "type": "target"},
            {"x": 1080, "y": 1280, "type": "obstacle"}
        ]
        return tiles
    
    def calculate_move(self, tiles):
        """计算移动策略"""
        # 简单的移动策略：找到可移动方块，移动到目标位置
        movable_tile = None
        target_tile = None
        
        for tile in tiles:
            if tile["type"] == "movable":
                movable_tile = tile
            elif tile["type"] == "target":
                target_tile = tile
        
        if movable_tile and target_tile:
            return {
                "from": movable_tile,
                "to": target_tile
            }
        return None
    
    def execute_move(self, move):
        """执行移动操作"""
        if not move:
            return False
        
        from_tile = move["from"]
        to_tile = move["to"]
        
        # 点击可移动方块
        self.tap(from_tile["x"], from_tile["y"])
        self.wait(0.5)
        
        # 点击目标位置
        self.tap(to_tile["x"], to_tile["y"])
        self.wait(1)
        
        return True
    
    def handle_level_complete(self):
        """处理关卡完成"""
        self.print_success("关卡完成！")
        # 点击继续按钮或下一关按钮
        self.tap(720, 2000)  # 假设继续按钮在屏幕下方
        self.wait(2)
    
    def handle_game_over(self):
        """处理游戏结束"""
        self.print_error("游戏结束")
        # 点击重新开始按钮
        self.tap(720, 2000)  # 假设重新开始按钮在屏幕下方
        self.wait(2)
    
    def play_level(self):
        """玩一关游戏"""
        self.print_status("开始玩当前关卡...")
        
        max_moves = 50  # 最大移动次数
        move_count = 0
        
        while move_count < max_moves:
            # 检测游戏状态
            state = self.detect_game_state()
            
            if state == "level_complete":
                self.handle_level_complete()
                return True
            elif state == "game_over":
                self.handle_game_over()
                return False
            
            # 查找方块
            tiles = self.find_tiles()
            if not tiles:
                self.print_error("未找到方块")
                break
            
            # 计算移动
            move = self.calculate_move(tiles)
            if not move:
                self.print_error("无法计算移动策略")
                break
            
            # 执行移动
            if self.execute_move(move):
                move_count += 1
                self.print_status(f"执行第 {move_count} 次移动")
            else:
                self.print_error("移动执行失败")
                break
            
            # 等待游戏响应
            self.wait(1)
        
        self.print_error(f"达到最大移动次数 ({max_moves})")
        return False
    
    def auto_play(self, max_levels=10):
        """自动玩游戏"""
        self.print_status(f"开始自动游戏，目标：{max_levels} 关")
        
        for level in range(1, max_levels + 1):
            self.print_status(f"开始第 {level} 关")
            
            if self.play_level():
                self.print_success(f"第 {level} 关完成！")
            else:
                self.print_error(f"第 {level} 关失败")
                break
            
            # 关卡间等待
            self.wait(2)
        
        self.print_status("自动游戏结束")

def main():
    print("🎮 Tile Explorer 游戏自动化")
    print("=" * 50)
    
    bot = TileExplorerBot()
    
    try:
        # 开始自动游戏
        bot.auto_play(max_levels=5)  # 先玩5关测试
    except KeyboardInterrupt:
        print("\n用户中断游戏")
    except Exception as e:
        print(f"\n发生错误: {e}")

if __name__ == "__main__":
    main()
