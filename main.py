#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from fastapi import FastAPI, Request, File, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
import uvicorn
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_loader import DataLoader
from app_state import set_data_loader, get_data_loader
from routers import video_ranking, user_analysis, distribution, title_analysis

@asynccontextmanager
async def lifespan(app: FastAPI):
    data_loader = DataLoader()
    data_loader.load_data()
    set_data_loader(data_loader)
    print("数据加载完成！")
    yield
    print("服务关闭中...")

app = FastAPI(
    title="抖音数据分析系统",
    description="基于FastAPI的抖音视频数据分析平台",
    version="1.0.0",
    lifespan=lifespan
)

static_dir = os.path.join(os.path.dirname(__file__), "static")
templates_dir = os.path.join(os.path.dirname(__file__), "templates")
os.makedirs(static_dir, exist_ok=True)
os.makedirs(templates_dir, exist_ok=True)

app.mount("/static", StaticFiles(directory=static_dir), name="static")
templates = Jinja2Templates(directory=templates_dir)

app.include_router(video_ranking.router, prefix="/api/video", tags=["视频排行"])
app.include_router(user_analysis.router, prefix="/api/user", tags=["用户分析"])
app.include_router(distribution.router, prefix="/api/distribution", tags=["分布分析"])
app.include_router(title_analysis.router, prefix="/api/title", tags=["标题分析"])

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/video-ranking", response_class=HTMLResponse)
async def video_ranking_page(request: Request):
    return templates.TemplateResponse("video_ranking.html", {"request": request})

@app.get("/user-analysis", response_class=HTMLResponse)
async def user_analysis_page(request: Request):
    return templates.TemplateResponse("user_analysis.html", {"request": request})

@app.get("/hot-ranking", response_class=HTMLResponse)
async def hot_ranking_page(request: Request):
    return templates.TemplateResponse("hot_ranking.html", {"request": request})

@app.get("/distribution", response_class=HTMLResponse)
async def distribution_page(request: Request):
    return templates.TemplateResponse("distribution.html", {"request": request})

@app.get("/title-analysis", response_class=HTMLResponse)
async def title_analysis_page(request: Request):
    return templates.TemplateResponse("title_analysis.html", {"request": request})

@app.get("/upload", response_class=HTMLResponse)
async def upload_page(request: Request):
    return templates.TemplateResponse("upload.html", {"request": request})

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        content = await file.read()
        filename = file.filename
        
        data_dir = os.path.join(os.path.dirname(__file__), "data")
        os.makedirs(data_dir, exist_ok=True)
        
        save_path = os.path.join(data_dir, filename)
        with open(save_path, "wb") as f:
            f.write(content)
        
        data_loader = DataLoader(save_path)
        data_loader.load_data()
        set_data_loader(data_loader)
        
        return JSONResponse(content={
            "success": True,
            "message": "文件上传成功！共加载 {} 条数据".format(len(data_loader.all_videos)),
            "file_path": save_path
        })
    except Exception as e:
        return JSONResponse(content={
            "success": False,
            "message": str(e)
        }, status_code=500)

@app.get("/api/stats")
async def get_stats():
    data_loader = get_data_loader()
    if data_loader and data_loader.all_videos:
        return {
            "total_videos": len(data_loader.all_videos),
            "total_users": len(data_loader.user_videos),
            "avg_digg": round(data_loader.avg_digg, 2) if data_loader.avg_digg else 0,
            "avg_forward": round(data_loader.avg_forward, 2) if data_loader.avg_forward else 0
        }
    return {
        "total_videos": 0,
        "total_users": 0,
        "avg_digg": 0,
        "avg_forward": 0
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
