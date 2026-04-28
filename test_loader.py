#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("测试数据加载模块")
print("=" * 60)

try:
    from data_loader import DataLoader
    print("[OK] 成功导入 DataLoader")
except ImportError as e:
    print("[ERROR] 导入 DataLoader 失败: {}".format(e))
    sys.exit(1)

try:
    dl = DataLoader()
    print("[OK] DataLoader 实例化成功")
except Exception as e:
    print("[ERROR] DataLoader 实例化失败: {}".format(e))
    sys.exit(1)

try:
    dl.load_data()
    print("[OK] 数据加载成功，共 {} 条视频".format(len(dl.all_videos)))
except Exception as e:
    print("[ERROR] 数据加载失败: {}".format(e))
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("测试核心功能")
print("=" * 60)

try:
    top_videos = dl.get_top_videos(10)
    print("[OK] 成功获取 Top 10 视频")
    for i, v in enumerate(top_videos[:3]):
        print("  {}. rating={}, digg={}".format(i+1, v['rating'], v['digg_count']))
except Exception as e:
    print("[ERROR] 获取 Top 视频失败: {}".format(e))
    import traceback
    traceback.print_exc()

try:
    user_stats = dl.get_user_stats_sorted(limit=5)
    print("\n[OK] 成功获取用户统计")
    for i, u in enumerate(user_stats[:3]):
        print("  {}. uid={}, total_digg={}".format(i+1, u['uid'], u['total_digg']))
except Exception as e:
    print("[ERROR] 获取用户统计失败: {}".format(e))
    import traceback
    traceback.print_exc()

try:
    digg_dist = dl.get_digg_distribution()
    print("\n[OK] 成功获取点赞分布")
    for k, v in list(digg_dist['distribution'].items())[:5]:
        print("  {}: {} 条".format(k, v))
except Exception as e:
    print("[ERROR] 获取点赞分布失败: {}".format(e))
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("检查可选依赖")
print("=" * 60)

try:
    import jieba
    print("[OK] jieba 已安装")
except ImportError:
    print("[INFO] jieba 未安装（标题分析功能将不可用）")

try:
    from wordcloud import WordCloud
    print("[OK] wordcloud 已安装")
except ImportError:
    print("[INFO] wordcloud 未安装（词云功能将不可用）")

try:
    import fastapi
    print("[OK] fastapi 已安装: {}".format(getattr(fastapi, '__version__', 'unknown')))
except ImportError:
    print("[INFO] fastapi 未安装（Web服务将不可用）")

try:
    import uvicorn
    print("[OK] uvicorn 已安装: {}".format(getattr(uvicorn, '__version__', 'unknown')))
except ImportError:
    print("[INFO] uvicorn 未安装（Web服务将不可用）")

try:
    from fastapi import FastAPI
    from fastapi.staticfiles import StaticFiles
    from fastapi.templating import Jinja2Templates
    print("[OK] FastAPI 组件可导入")
except ImportError as e:
    print("[INFO] FastAPI 组件不可用: {}".format(e))

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)
