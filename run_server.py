#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("正在安装必要的依赖包...")

packages = [
    "fastapi",
    "uvicorn",
    "jinja2",
    "python-multipart",
    "matplotlib",
    "wordcloud",
    "jieba",
    "mrjob"
]

for package in packages:
    print(f"安装 {package}...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])

print("\n所有依赖安装完成！")
print("\n正在启动服务器...")

from main import app
import uvicorn

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)
