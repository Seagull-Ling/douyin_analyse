#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from typing import Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app_state import get_data_loader

router = APIRouter()

@router.get("/digg")
async def get_digg_distribution():
    data_loader = get_data_loader()
    if not data_loader or not data_loader.all_videos:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    result = data_loader.get_digg_distribution()
    return result

@router.get("/digg/chart")
async def get_digg_chart_data():
    data_loader = get_data_loader()
    if not data_loader or not data_loader.all_videos:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    result = data_loader.get_digg_distribution()
    
    return {
        "labels": list(result["distribution"].keys()),
        "counts": list(result["distribution"].values()),
        "stats": {
            "total": result["count"],
            "min": result["min"],
            "max": result["max"],
            "median": result["median"]
        }
    }

@router.get("/user-activity")
async def get_user_activity():
    data_loader = get_data_loader()
    if not data_loader or not data_loader.user_stats:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    user_stats_list = list(data_loader.user_stats.values())
    
    video_count_bins = [0, 1, 3, 5, 10, 20, 50, float('inf')]
    bin_labels = ['1条', '2-3条', '4-5条', '6-10条', '11-20条', '21-50条', '50条+']
    
    distribution = {label: 0 for label in bin_labels}
    
    for user in user_stats_list:
        count = user["video_count"]
        for i in range(len(video_count_bins) - 1):
            if video_count_bins[i] <= count < video_count_bins[i + 1]:
                distribution[bin_labels[i]] += 1
                break
    
    total_digg_per_user = [u["total_digg"] for u in user_stats_list]
    
    return {
        "video_count_distribution": distribution,
        "total_users": len(user_stats_list),
        "avg_videos_per_user": round(len(data_loader.all_videos) / len(user_stats_list), 2),
        "max_videos_per_user": max([u["video_count"] for u in user_stats_list]),
        "top_digg_users": [
            {
                "uid": u["uid"],
                "total_digg": u["total_digg"],
                "video_count": u["video_count"]
            }
            for u in sorted(user_stats_list, key=lambda x: x["total_digg"], reverse=True)[:10]
        ]
    }

@router.get("/user-activity/chart")
async def get_user_activity_chart():
    data_loader = get_data_loader()
    if not data_loader or not data_loader.user_stats:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    activity_data = get_user_activity()
    
    return {
        "video_count_labels": list(activity_data["video_count_distribution"].keys()),
        "video_count_values": list(activity_data["video_count_distribution"].values()),
        "top_digg_labels": [f"用户{i+1}" for i in range(len(activity_data["top_digg_users"]))],
        "top_digg_values": [u["total_digg"] for u in activity_data["top_digg_users"]],
        "top_digg_uids": [u["uid"] for u in activity_data["top_digg_users"]]
    }
