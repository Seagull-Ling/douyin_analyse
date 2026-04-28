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

@router.get("/ranking")
async def get_video_ranking(
    limit: Optional[int] = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query("rating")
):
    data_loader = get_data_loader()
    if not data_loader or not data_loader.sorted_videos:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    videos = data_loader.sorted_videos[:limit]
    
    return {
        "total": len(data_loader.sorted_videos),
        "limit": limit,
        "videos": [
            {
                "rank": i + 1,
                "aweme_id": v["aweme_id"],
                "uid": v["uid"],
                "title": v["title"][:50] + "..." if len(v["title"]) > 50 else v["title"],
                "digg_count": v["digg_count"],
                "forward_count": v["forward_count"],
                "rating": v["rating"],
                "cover_url": v["cover_url_list"][0] if v["cover_url_list"] else ""
            }
            for i, v in enumerate(videos)
        ]
    }

@router.get("/ranking/chart")
async def get_ranking_chart_data(
    limit: Optional[int] = Query(20, ge=5, le=50)
):
    data_loader = get_data_loader()
    if not data_loader or not data_loader.sorted_videos:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    videos = data_loader.sorted_videos[:limit]
    
    return {
        "labels": [f"视频{i+1}" for i in range(len(videos))],
        "ratings": [v["rating"] for v in videos],
        "digg_counts": [v["digg_count"] for v in videos],
        "forward_counts": [v["forward_count"] for v in videos],
        "titles": [
            v["title"][:20] + "..." if len(v["title"]) > 20 else v["title"]
            for v in videos
        ]
    }

@router.get("/rating/distribution")
async def get_rating_distribution():
    data_loader = get_data_loader()
    if not data_loader or not data_loader.all_videos:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    ratings = [v["rating"] for v in data_loader.all_videos]
    
    bins = [0, 100, 500, 1000, 5000, 10000, 50000, 100000, float('inf')]
    bin_labels = ['0-100', '100-500', '500-1000', '1000-5000', '5000-1万', '1万-5万', '5万-10万', '10万+']
    
    distribution = {label: 0 for label in bin_labels}
    
    for r in ratings:
        for i in range(len(bins) - 1):
            if bins[i] <= r < bins[i + 1]:
                distribution[bin_labels[i]] += 1
                break
    
    return {
        "distribution": distribution,
        "total": len(ratings),
        "min_rating": min(ratings) if ratings else 0,
        "max_rating": max(ratings) if ratings else 0,
        "avg_rating": round(sum(ratings) / len(ratings), 2) if ratings else 0
    }
