# Mumu模拟器控制项目

## 项目简介
这个项目可以自动控制Mumu模拟器并启动tile explorer应用。

## 文件说明
- `mumu_controller.py` - 基础版本控制器
- `mumu_controller_final.py` - 最终版本控制器（支持多平台、配置化）
- `complete_solution.py` - 完整解决方案（推荐使用）
- `quick_start.py` - 快速启动脚本
- `config.json` - 配置文件

## 使用方法

### 1. 启动Mumu模拟器
首先需要手动启动Mumu模拟器应用。

### 2. 启用ADB调试
在Mumu模拟器中：
- 点击右上角设置按钮
- 进入"开发者"选项卡
- 确保"优先使用默认ADB端口(5555)"已勾选

### 3. 运行项目
推荐使用完整解决方案：
```bash
python3 complete_solution.py
```

或者使用快速启动（需要先连接）：
```bash
python3 quick_start.py
```

## 故障排除
如果遇到连接问题，请：
1. 确保Mumu模拟器已启动
2. 确保ADB调试已启用
3. 重启Mumu模拟器
4. 运行 `python3 complete_solution.py` 进行自动诊断和修复

## 系统要求
- macOS系统
- Python 3.6+
- Mumu模拟器已安装
# air_test
