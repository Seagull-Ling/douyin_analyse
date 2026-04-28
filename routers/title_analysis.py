#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse, FileResponse
from typing import Optional
import sys
import os
import io
import base64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app_state import get_data_loader

router = APIRouter()

def set_chinese_font():
    font_paths = [
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simsun.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf"
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                from matplotlib.font_manager import FontProperties
                font = FontProperties(fname=font_path, size=12)
                plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'SimSun', 'KaiTi']
                plt.rcParams['axes.unicode_minus'] = False
                return font
            except:
                continue
    
    plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    return None

@router.get("/keywords")
async def get_title_keywords(
    top_n: Optional[int] = Query(50, ge=10, le=200)
):
    data_loader = get_data_loader()
    if not data_loader or not data_loader.all_videos:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    try:
        keywords = data_loader.get_keywords_from_titles(top_n=top_n)
    except ImportError:
        return JSONResponse(content={"error": "请安装jieba库: pip install jieba"}, status_code=500)
    
    return {
        "total_keywords": len(keywords),
        "keywords": [
            {
                "word": k[0],
                "count": k[1],
                "rank": i + 1
            }
            for i, k in enumerate(keywords)
        ]
    }

@router.get("/keywords/wordcloud")
async def get_wordcloud(
    top_n: Optional[int] = Query(100, ge=50, le=500)
):
    data_loader = get_data_loader()
    if not data_loader or not data_loader.all_videos:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    try:
        from wordcloud import WordCloud
    except ImportError:
        return JSONResponse(content={"error": "请安装wordcloud库: pip install wordcloud"}, status_code=500)
    
    try:
        keywords = data_loader.get_keywords_from_titles(top_n=top_n)
    except ImportError:
        return JSONResponse(content={"error": "请安装jieba库: pip install jieba"}, status_code=500)
    
    word_freq = {k[0]: k[1] for k in keywords}
    
    font_path = None
    font_candidates = [
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simsun.ttc"
    ]
    for fp in font_candidates:
        if os.path.exists(fp):
            font_path = fp
            break
    
    try:
        wc = WordCloud(
            font_path=font_path,
            width=800,
            height=400,
            background_color='white',
            max_words=top_n,
            max_font_size=100,
            random_state=42,
            collocations=False
        )
        wc.generate_from_frequencies(word_freq)
        
        img_buffer = io.BytesIO()
        wc.to_image().save(img_buffer, format='PNG')
        img_buffer.seek(0)
        
        img_base64 = base64.b64encode(img_buffer.getvalue()).decode('utf-8')
        
        return {
            "wordcloud": f"data:image/png;base64,{img_base64}",
            "total_words": len(word_freq)
        }
    except Exception as e:
        return JSONResponse(content={"error": f"生成词云失败: {str(e)}"}, status_code=500)

@router.get("/classification")
async def get_title_classification():
    data_loader = get_data_loader()
    if not data_loader or not data_loader.all_videos:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    try:
        result = data_loader.classify_titles()
    except ImportError:
        return JSONResponse(content={"error": "请安装jieba库: pip install jieba"}, status_code=500)
    
    return result

@router.get("/classification/chart")
async def get_classification_chart():
    data_loader = get_data_loader()
    if not data_loader or not data_loader.all_videos:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    try:
        result = data_loader.classify_titles()
    except ImportError:
        return JSONResponse(content={"error": "请安装jieba库: pip install jieba"}, status_code=500)
    
    return {
        "labels": list(result["counts"].keys()),
        "counts": list(result["counts"].values()),
        "percentages": list(result["percentages"].values()),
        "total": result["total"]
    }

@router.get("/hot-topics")
async def get_hot_topics(
    top_n: Optional[int] = Query(20, ge=5, le=50)
):
    data_loader = get_data_loader()
    if not data_loader or not data_loader.all_videos:
        return JSONResponse(content={"error": "数据未加载"}, status_code=500)
    
    titles = data_loader.get_all_titles()
    
    import re
    topic_pattern = r'#([^#]+)#'
    
    topics = []
    for title in titles:
        matches = re.findall(topic_pattern, title)
        topics.extend(matches)
    
    from collections import Counter
    topic_counts = Counter(topics)
    
    hot_topics = topic_counts.most_common(top_n)
    
    return {
        "total_topics": len(topics),
        "unique_topics": len(topic_counts),
        "hot_topics": [
            {
                "topic": f"#{t[0]}#",
                "count": t[1],
                "rank": i + 1
            }
            for i, t in enumerate(hot_topics)
        ]
    }
