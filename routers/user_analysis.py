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

@router.get("/stats")
async def get_user_stats(
    limit: Optional[int] = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query("total_digg", enum=["total_digg", "total_forward", "video_count", "digg_exp"])
):
    data_loader = get_data_loader()
    if not data_loader or not data_loader.user_stats:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    users = data_loader.get_user_stats_sorted(sort_by=sort_by, limit=limit)
    
    return {
        "total_users": len(data_loader.user_stats),
        "limit": limit,
        "sort_by": sort_by,
        "users": [
            {
                "rank": i + 1,
                "uid": u["uid"],
                "total_digg": u["total_digg"],
                "total_forward": u["total_forward"],
                "video_count": u["video_count"],
                "digg_variance": u["digg_variance"],
                "forward_variance": u["forward_variance"],
                "digg_exp": u["digg_exp"],
                "forward_exp": u["forward_exp"],
                "avg_digg_per_video": round(u["total_digg"] / u["video_count"], 2) if u["video_count"] > 0 else 0
            }
            for i, u in enumerate(users)
        ]
    }

@router.get("/stats/chart")
async def get_user_stats_chart(
    limit: Optional[int] = Query(15, ge=5, le=30),
    sort_by: Optional[str] = Query("total_digg")
):
    data_loader = get_data_loader()
    if not data_loader or not data_loader.user_stats:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    users = data_loader.get_user_stats_sorted(sort_by=sort_by, limit=limit)
    
    return {
        "labels": [f"用户{i+1}" for i in range(len(users))],
        "uids": [u["uid"] for u in users],
        "total_digg": [u["total_digg"] for u in users],
        "total_forward": [u["total_forward"] for u in users],
        "video_counts": [u["video_count"] for u in users],
        "digg_exp": [u["digg_exp"] for u in users]
    }

@router.get("/{uid}")
async def get_user_detail(uid: str):
    data_loader = get_data_loader()
    if not data_loader or not data_loader.user_stats:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    if uid not in data_loader.user_stats:
        return JSONResponse(content={"error": "用户不存在"}, status_code=404)
    
    user_info = data_loader.user_stats[uid]
    
    return {
        "uid": uid,
        "total_digg": user_info["total_digg"],
        "total_forward": user_info["total_forward"],
        "video_count": user_info["video_count"],
        "digg_variance": user_info["digg_variance"],
        "forward_variance": user_info["forward_variance"],
        "digg_exp": user_info["digg_exp"],
        "forward_exp": user_info["forward_exp"],
        "videos": [
            {
                "aweme_id": v["aweme_id"],
                "title": v["title"],
                "digg_count": v["digg_count"],
                "forward_count": v["forward_count"],
                "rating": v["rating"]
            }
            for v in user_info["videos"][:20]
        ]
    }
