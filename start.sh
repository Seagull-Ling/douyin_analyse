#!/bin/bash
echo "========================================"
echo "抖音数据分析系统启动脚本"
echo "========================================"
echo

echo "[步骤1] 检查并安装依赖..."
pip install fastapi uvicorn jinja2 python-multipart matplotlib jieba wordcloud -q

echo
echo "[步骤2] 启动服务器..."
echo
echo "服务器即将启动，请访问: http://127.0.0.1:8000"
echo
python main.py
