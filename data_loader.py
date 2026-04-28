#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import os
import sys
from collections import defaultdict, Counter
import math

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from video_parse import VideoParser
from tool import var, exp, analyse

class DataLoader:
    def __init__(self, data_file=None):
        self.data_file = data_file or os.path.join(
            os.path.dirname(__file__), "video_data_2w.json"
        )
        self.all_videos = []
        self.sorted_videos = []
        self.user_videos = defaultdict(list)
        self.user_stats = {}
        self.avg_digg = 0
        self.avg_forward = 0
        
    def load_data(self):
        if not os.path.exists(self.data_file):
            raise FileNotFoundError("数据文件不存在: {}".format(self.data_file))
        
        print("正在加载数据文件: {}".format(self.data_file))
        
        all_digg = []
        all_forward = []
        error_count = 0
        success_count = 0
        
        with open(self.data_file, 'r', encoding='utf-8') as f:
            line_num = 0
            for line in f:
                line_num += 1
                line = line.strip()
                if not line:
                    continue
                try:
                    parser = VideoParser()
                    parser.parse(line)
                    video_dict = parser.to_dict()
                    
                    if not video_dict.get('uid'):
                        video_dict['uid'] = 'unknown_' + str(line_num)
                    
                    self.all_videos.append(video_dict)
                    self.user_videos[video_dict['uid']].append(video_dict)
                    
                    all_digg.append(video_dict['digg_count'])
                    all_forward.append(video_dict['forward_count'])
                    success_count += 1
                    
                except Exception as e:
                    error_count += 1
                    if error_count <= 3:
                        print("行 {} 解析错误: {}".format(line_num, str(e)))
                    continue
        
        print("成功加载 {} 条视频数据".format(success_count))
        if error_count > 0:
            print("跳过 {} 条解析失败的数据".format(error_count))
        
        self.sorted_videos = sorted(
            self.all_videos, 
            key=lambda x: x['rating'], 
            reverse=True
        )
        
        self.avg_digg = sum(all_digg) / len(all_digg) if all_digg else 0
        self.avg_forward = sum(all_forward) / len(all_forward) if all_forward else 0
        
        self._calculate_user_stats()
        
    def _calculate_user_stats(self):
        for uid, videos in self.user_videos.items():
            values_list = []
            for video in videos:
                values_list.append(
                    f"{video['digg_count']}$${video['forward_count']}$${json.dumps(video)}"
                )
            
            total_digg, total_forward, digg_variance, forward_variance, digg_exp, forward_exp = analyse(values_list)
            
            self.user_stats[uid] = {
                "uid": uid,
                "total_digg": total_digg,
                "total_forward": total_forward,
                "digg_variance": digg_variance,
                "forward_variance": forward_variance,
                "digg_exp": digg_exp,
                "forward_exp": forward_exp,
                "video_count": len(videos),
                "videos": videos
            }
        
        print(f"共统计 {len(self.user_stats)} 个用户数据")
    
    def get_top_videos(self, n=20):
        return self.sorted_videos[:n]
    
    def get_user_stats_sorted(self, sort_by="total_digg", limit=20):
        sorted_users = sorted(
            self.user_stats.values(),
            key=lambda x: x[sort_by],
            reverse=True
        )
        return sorted_users[:limit]
    
    def get_digg_distribution(self):
        digg_values = [v['digg_count'] for v in self.all_videos]
        
        bins = [0, 100, 1000, 5000, 10000, 50000, 100000, 500000, 1000000, float('inf')]
        bin_labels = ['0-100', '100-1000', '1000-5000', '5000-1万', '1万-5万', '5万-10万', '10万-50万', '50万-100万', '100万+']
        
        distribution = {label: 0 for label in bin_labels}
        
        for digg in digg_values:
            for i in range(len(bins) - 1):
                if bins[i] <= digg < bins[i + 1]:
                    distribution[bin_labels[i]] += 1
                    break
        
        return {
            "distribution": distribution,
            "count": len(digg_values),
            "min": min(digg_values) if digg_values else 0,
            "max": max(digg_values) if digg_values else 0,
            "median": sorted(digg_values)[len(digg_values)//2] if digg_values else 0
        }
    
    def get_all_titles(self):
        return [v['title'] for v in self.all_videos if v['title'] and v['title'] != "抖音-原创音乐短视频社区"]
    
    def get_keywords_from_titles(self, top_n=50):
        import jieba
        import re
        
        titles = self.get_all_titles()
        all_words = []
        
        stop_words = set([
            '的', '是', '在', '了', '和', '与', '或', '及', '有', '不', '这', '那', 
            '我', '你', '他', '她', '它', '们', '就', '也', '都', '能', '会', '要',
            '之', '以', '为', '于', '上', '下', '中', '从', '到', '把', '被', '让',
            '给', '向', '对', '跟', '和', '跟', '同', '与', '比', '较', '啊', '吧',
            '呢', '吗', '呀', '哦', '嗯', '哈', '啦', '喽', '呗', '嘛', '着', '过',
            '地', '得', '很', '太', '更', '最', '非常', '特别', '这个', '那个',
            '什么', '怎么', '为什么', '哪', '谁', '多少', '几', '抖音', '原创',
            '音乐', '短视频', '社区', '视频', '播放', '下载', '分享', '收藏'
        ])
        
        for title in titles:
            words = jieba.cut(title)
            for word in words:
                if len(word) > 1 and word not in stop_words and not re.match(r'^\d+$', word):
                    all_words.append(word)
        
        word_counts = Counter(all_words)
        return word_counts.most_common(top_n)
    
    def classify_titles(self):
        import jieba
        import re
        
        categories = {
            "美食": ["吃", "美食", "做饭", "菜谱", "好吃", "探店", "火锅", "烧烤", "奶茶", "咖啡", "蛋糕", "甜点"],
            "音乐": ["唱歌", "音乐", "歌曲", "翻唱", "原唱", "舞蹈", "跳舞", "DJ", "演唱会", "歌手", "乐队"],
            "生活日常": ["日常", "vlog", "生活", "记录", "分享", "日常vlog", "我的一天", "生活记录"],
            "游戏": ["游戏", "王者", "荣耀", "吃鸡", "英雄联盟", "LOL", "手游", "电竞", "主播", "直播"],
            "美妆时尚": ["化妆", "美妆", "护肤", "穿搭", "时尚", "口红", "眼影", "面膜", "美容", "美甲"],
            "搞笑": ["搞笑", "哈哈", "笑死", "沙雕", "搞笑视频", "恶搞", "段子", "幽默"],
            "宠物": ["宠物", "猫", "狗", "猫咪", "狗狗", "萌宠", "铲屎官", "小猫", "小狗"],
            "育儿亲子": ["宝宝", "孩子", "妈妈", "育儿", "亲子", "孕期", "早教", "婴儿", "萌娃"],
            "汽车": ["汽车", "车", "开车", "驾校", "考驾照", "买车", "二手车", "豪车", "跑车"],
            "科技数码": ["手机", "电脑", "科技", "数码", "评测", "开箱", "苹果", "华为", "小米", "软件"]
        }
        
        category_counts = {cat: 0 for cat in categories}
        category_counts["其他"] = 0
        
        titles = self.get_all_titles()
        
        for title in titles:
            words = set(jieba.cut(title))
            classified = False
            
            for cat, keywords in categories.items():
                for keyword in keywords:
                    if keyword in words or keyword in title:
                        category_counts[cat] += 1
                        classified = True
                        break
                if classified:
                    break
            
            if not classified:
                category_counts["其他"] += 1
        
        total = sum(category_counts.values())
        
        return {
            "counts": category_counts,
            "total": total,
            "percentages": {k: round(v/total*100, 2) if total > 0 else 0 for k, v in category_counts.items()}
        }
