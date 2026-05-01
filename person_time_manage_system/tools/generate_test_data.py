#!/usr/bin/env python
# -*- coding: utf-8 -*-

import random
import string
from datetime import datetime, timedelta
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import SqlTools, DateTools

CATEGORIES = ["学习", "工作", "睡觉", "运动", "娱乐", "杂"]
ACTIVITIES = {
    "学习": ["看书", "编程", "背单词", "上网课", "做笔记", "复习", "预习", "学英语", "学数学", "阅读"],
    "工作": ["写代码", "开会", "写文档", "做报告", "改bug", "重构代码", "代码审查", "需求分析", "系统设计"],
    "睡觉": ["午睡", "夜间睡眠", "小憩", "休息"],
    "运动": ["跑步", "健身", "游泳", "打球", "瑜伽", "散步", "骑车", "爬山", "俯卧撑"],
    "娱乐": ["看电影", "玩游戏", "追剧", "听音乐", "刷短视频", "聊天", "看小说", "旅游"],
    "杂": ["吃饭", "购物", "家务", "洗漱", "通勤", "等待", "其他"]
}

def generate_random_time():
    hour = random.randint(0, 22)
    minute = random.choice([0, 30])
    return f"{hour:02d}:{minute:02d}:00"

def generate_duration():
    durations = [30, 45, 60, 90, 120]
    return random.choice(durations)

def add_minutes_to_time(time_str, minutes):
    dt = datetime.strptime(time_str, "%H:%M:%S")
    dt += timedelta(minutes=minutes)
    return dt.strftime("%H:%M:%S")

def generate_test_data_for_months(months_back=6):
    """生成过去N个月的测试数据"""
    
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    start_date = today - timedelta(days=months_back * 30)
    
    user_id = 1
    
    all_time_details = []
    all_everyday_cache = {}
    
    current_date = start_date
    while current_date <= today:
        date_str = current_date.strftime("%Y-%m-%d")
        
        records_per_day = random.randint(6, 12)
        
        for _ in range(records_per_day):
            category = random.choices(
                CATEGORIES,
                weights=[0.25, 0.25, 0.2, 0.1, 0.1, 0.1],
                k=1
            )[0]
            
            activity = random.choice(ACTIVITIES[category])
            start_time = generate_random_time()
            during = generate_duration()
            end_time = add_minutes_to_time(start_time, during)
            
            record = {
                "user_id": user_id,
                "category": category,
                "description": activity,
                "date_str": date_str,
                "week_nums": current_date.weekday() + 1,
                "start_time": start_time,
                "end_time": end_time,
                "during": during,
                "second_category": activity,
                "md5": ''.join(random.sample(string.ascii_letters + string.digits, 32)),
                "only_key": f"{user_id}{date_str}{start_time}{end_time}"
            }
            
            all_time_details.append(record)
            
            cache_key = f"{date_str}_{category}"
            if cache_key not in all_everyday_cache:
                week_start, week_end = DateTools.calc_week_begin_end_date(date_str)
                all_everyday_cache[cache_key] = {
                    "user_id": user_id,
                    "date_str": date_str,
                    "week_start_str": week_start,
                    "week_end_str": week_end,
                    "year_str": date_str[:4],
                    "month_str": date_str[:7],
                    "category": category,
                    "during": 0,
                    "nums": 0,
                    "word_cloud": []
                }
            
            all_everyday_cache[cache_key]["during"] += during
            all_everyday_cache[cache_key]["nums"] += 1
            all_everyday_cache[cache_key]["word_cloud"].append(activity)
        
        current_date += timedelta(days=1)
    
    if all_time_details:
        time_detail_df = pd.DataFrame(all_time_details)
        time_detail_df = time_detail_df.drop_duplicates(subset=["only_key"], keep="first")
        
        print(f"生成 {len(time_detail_df)} 条时间记录...")
        
        is_update, update_date_list = SqlTools.update_time_details_df(
            user_id,
            start_date.strftime("%Y-%m-%d"),
            today.strftime("%Y-%m-%d"),
            time_detail_df
        )
        print(f"时间记录保存完成，更新了 {len(update_date_list)} 天的数据")
    
    cache_records = []
    for cache_key, cache_data in all_everyday_cache.items():
        cache_data["word_cloud"] = ",".join(cache_data["word_cloud"])
        cache_data["only_key"] = f"{cache_data['user_id']}{cache_data['date_str']}{cache_data['category']}"
        cache_data["md5"] = ''.join(random.sample(string.ascii_letters + string.digits, 32))
        cache_records.append(cache_data)
    
    if cache_records:
        everyday_cache_df = pd.DataFrame(cache_records)
        print(f"生成 {len(everyday_cache_df)} 条缓存记录...")
        
        is_update, update_date_list = SqlTools.update_everyday_cache_df(
            user_id,
            start_date.strftime("%Y-%m-%d"),
            today.strftime("%Y-%m-%d"),
            everyday_cache_df
        )
        print(f"缓存记录保存完成，更新了 {len(update_date_list)} 天的数据")
    
    print("\n数据生成完成！")
    print(f"开始日期: {start_date.strftime('%Y-%m-%d')}")
    print(f"结束日期: {today.strftime('%Y-%m-%d')}")
    print(f"总记录数: {len(all_time_details)}")


if __name__ == "__main__":
    print("开始生成测试数据...")
    generate_test_data_for_months(months_back=6)
