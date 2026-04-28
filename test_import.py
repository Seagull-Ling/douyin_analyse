#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("测试导入链 - 检查循环导入问题")
print("=" * 60)

print("\n[步骤1] 导入 app_state...")
try:
    import app_state
    print("[OK] app_state 导入成功")
except Exception as e:
    print("[ERROR] app_state 导入失败: {}".format(e))
    sys.exit(1)

print("\n[步骤2] 导入 data_loader...")
try:
    from data_loader import DataLoader
    print("[OK] data_loader 导入成功")
except Exception as e:
    print("[ERROR] data_loader 导入失败: {}".format(e))
    sys.exit(1)

print("\n[步骤3] 导入路由模块...")

try:
    from routers import video_ranking
    print("[OK] video_ranking 导入成功")
except Exception as e:
    print("[ERROR] video_ranking 导入失败: {}".format(e))
    import traceback
    traceback.print_exc()
    sys.exit(1)

try:
    from routers import user_analysis
    print("[OK] user_analysis 导入成功")
except Exception as e:
    print("[ERROR] user_analysis 导入失败: {}".format(e))
    sys.exit(1)

try:
    from routers import distribution
    print("[OK] distribution 导入成功")
except Exception as e:
    print("[ERROR] distribution 导入失败: {}".format(e))
    sys.exit(1)

try:
    from routers import title_analysis
    print("[OK] title_analysis 导入成功")
except Exception as e:
    print("[ERROR] title_analysis 导入失败: {}".format(e))
    sys.exit(1)

print("\n[步骤4] 导入 main...")
try:
    import main
    print("[OK] main 导入成功")
except Exception as e:
    print("[ERROR] main 导入失败: {}".format(e))
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("所有导入测试通过！循环导入问题已修复。")
print("=" * 60)

print("\n现在可以运行: python main.py")
print("然后访问: http://127.0.0.1:8000")
