#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time : 2024/01/01
# @Author : 
# @File : init_db.py
# @Software: PyCharm
# 初始化数据库脚本

import sys
import os

# 确保工具路径可用
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tools import SqlTools
from tools.Entity import User_Info, Time_Details, Everyday_Cache

import sqlite3
import hashlib
import random
import string
from datetime import datetime, timedelta
import pandas as pd


def init_database():
    """初始化数据库"""
    print("正在初始化数据库...")
    
    # 确保数据目录存在
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        
    db_path = os.path.join(data_dir, 'sqlit3.db')
    
    # 连接数据库（会自动创建）
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 创建用户表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name VARCHAR(128) UNIQUE,
            password VARCHAR(128),
            active INTEGER DEFAULT 1,
            auth_token_file VARCHAR(256),
            calender_server VARCHAR(128),
            calender_name VARCHAR(128),
            email VARCHAR(128),
            auth_code TEXT
        )
    ''')
    
    # 创建时间表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS time_details (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            date_str VARCHAR(10),
            week_nums INTEGER,
            category VARCHAR(16),
            second_category VARCHAR(16),
            start_time VARCHAR(10),
            end_time VARCHAR(10),
            during INTEGER,
            description TEXT,
            only_key VARCHAR(256) UNIQUE,
            md5 VARCHAR(128),
            FOREIGN KEY (user_id) REFERENCES user_info(id)
        )
    ''')
    
    # 创建缓存表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS everyday_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            date_str VARCHAR(10),
            week_start_str VARCHAR(10),
            week_end_str VARCHAR(10),
            year_str VARCHAR(4),
            month_str VARCHAR(7),
            category VARCHAR(16),
            during INTEGER,
            nums INTEGER,
            word_cloud TEXT,
            only_key VARCHAR(256) UNIQUE,
            md5 VARCHAR(128),
            FOREIGN KEY (user_id) REFERENCES user_info(id)
        )
    ''')
    
    # 检查默认用户是否存在
    cursor.execute("SELECT * FROM user_info WHERE user_name = 'admin'")
    if cursor.fetchone() is None:
        print("创建默认用户: admin / admin")
        cursor.execute('''
            INSERT INTO user_info (user_name, password, active, calender_server, calender_name)
            VALUES ('admin', 'admin', 1, 'local', '本地时间日志')
        ''')
        
    conn.commit()
    conn.close()
    
    print(f"数据库已初始化: {db_path}")
    return db_path


def insert_sample_data():
    """插入示例数据"""
    print("正在插入示例数据...")
    
    # 获取数据库路径
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
    db_path = os.path.join(data_dir, 'sqlit3.db')
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 获取admin用户的id
    cursor.execute("SELECT id FROM user_info WHERE user_name = 'admin'")
    user_row = cursor.fetchone()
    if user_row is None:
        print("错误: 未找到admin用户")
        return
        
    user_id = user_row[0]
    
    # 删除现有示例数据（如果存在）
    cursor.execute("DELETE FROM time_details WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM everyday_cache WHERE user_id = ?", (user_id,))
    
    # 生成最近30天的示例数据
    categories = ['工作', '学习', '运动', '娱乐', '睡觉', '杂']
    descriptions = {
        '工作': ['项目开发', '会议', '代码审查', '需求分析', '文档编写', '技术调研', '系统维护', '客户沟通'],
        '学习': ['阅读技术书籍', '在线课程', '编程练习', '技术博客', '学习新框架', '算法练习', '英语学习', '数据分析'],
        '运动': ['跑步', '健身房', '游泳', '瑜伽', '骑行', '篮球', '羽毛球', '散步'],
        '娱乐': ['看电影', '游戏', '社交聚会', '旅行', '音乐', '绘画', '摄影', '追剧'],
        '睡觉': ['夜间睡眠', '午休', '小憩'],
        '杂': ['吃饭', '通勤', '购物', '家务', '个人护理', '等待', '其他']
    }
    
    # 时间分配比例
    time_distribution = {
        '工作': (60, 480),    # 1-8小时
        '学习': (30, 180),     # 0.5-3小时
        '运动': (30, 90),      # 0.5-1.5小时
        '娱乐': (60, 240),     # 1-4小时
        '睡觉': (420, 480),    # 7-8小时
        '杂': (60, 180)        # 1-3小时
    }
    
    now = datetime.now()
    
    all_records = []
    
    # 生成30天的数据
    for day_offset in range(29, -1, -1):
        current_date = now - timedelta(days=day_offset)
        date_str = current_date.strftime('%Y-%m-%d')
        weekday = current_date.weekday()  # 0=周一, 6=周日
        
        # 每天生成几个时间段
        day_records = []
        
        # 睡觉（每天都有）
        sleep_duration = random.randint(420, 480)
        day_records.append({
            'category': '睡觉',
            'description': '夜间睡眠',
            'start_time': '22:00:00',
            'end_time': f'{(22 + sleep_duration // 60) % 24:02d}:{sleep_duration % 60:02d}:00',
            'duration': sleep_duration
        })
        
        # 工作日（周一到周五）
        if weekday < 5:
            # 工作
            work_duration = random.randint(360, 480)  # 6-8小时
            day_records.append({
                'category': '工作',
                'description': random.choice(descriptions['工作']),
                'start_time': '09:00:00',
                'end_time': f'{(9 + work_duration // 60):02d}:{work_duration % 60:02d}:00',
                'duration': work_duration
            })
            
            # 学习
            study_duration = random.randint(30, 120)
            day_records.append({
                'category': '学习',
                'description': random.choice(descriptions['学习']),
                'start_time': '20:00:00',
                'end_time': f'{(20 + study_duration // 60):02d}:{study_duration % 60:02d}:00',
                'duration': study_duration
            })
            
            # 偶尔运动
            if random.random() < 0.4:
                exercise_duration = random.randint(30, 60)
                day_records.append({
                    'category': '运动',
                    'description': random.choice(descriptions['运动']),
                    'start_time': '18:00:00',
                    'end_time': f'{(18 + exercise_duration // 60):02d}:{exercise_duration % 60:02d}:00',
                    'duration': exercise_duration
                })
                
            # 娱乐
            entertainment_duration = random.randint(60, 120)
            day_records.append({
                'category': '娱乐',
                'description': random.choice(descriptions['娱乐']),
                'start_time': '21:00:00',
                'end_time': f'{(21 + entertainment_duration // 60):02d}:{entertainment_duration % 60:02d}:00',
                'duration': entertainment_duration
            })
            
            # 杂项
            other_duration = random.randint(60, 120)
            day_records.append({
                'category': '杂',
                'description': random.choice(descriptions['杂']),
                'start_time': '12:00:00',
                'end_time': f'{(12 + other_duration // 60):02d}:{other_duration % 60:02d}:00',
                'duration': other_duration
            })
            
        else:  # 周末
            # 工作（可能更少或没有）
            if random.random() < 0.3:
                work_duration = random.randint(120, 240)
                day_records.append({
                    'category': '工作',
                    'description': random.choice(descriptions['工作']),
                    'start_time': '10:00:00',
                    'end_time': f'{(10 + work_duration // 60):02d}:{work_duration % 60:02d}:00',
                    'duration': work_duration
                })
                
            # 学习
            study_duration = random.randint(60, 180)
            day_records.append({
                'category': '学习',
                'description': random.choice(descriptions['学习']),
                'start_time': '14:00:00',
                'end_time': f'{(14 + study_duration // 60):02d}:{study_duration % 60:02d}:00',
                'duration': study_duration
            })
            
            # 运动（周末更多）
            exercise_duration = random.randint(60, 120)
            day_records.append({
                'category': '运动',
                'description': random.choice(descriptions['运动']),
                'start_time': '09:00:00',
                'end_time': f'{(9 + exercise_duration // 60):02d}:{exercise_duration % 60:02d}:00',
                'duration': exercise_duration
            })
            
            # 娱乐（周末更多）
            entertainment_duration = random.randint(180, 300)
            day_records.append({
                'category': '娱乐',
                'description': random.choice(descriptions['娱乐']),
                'start_time': '19:00:00',
                'end_time': f'{(19 + entertainment_duration // 60):02d}:{entertainment_duration % 60:02d}:00',
                'duration': entertainment_duration
            })
            
            # 杂项
            other_duration = random.randint(120, 180)
            day_records.append({
                'category': '杂',
                'description': random.choice(descriptions['杂']),
                'start_time': '11:00:00',
                'end_time': f'{(11 + other_duration // 60):02d}:{other_duration % 60:02d}:00',
                'duration': other_duration
            })
            
        # 添加到所有记录
        for i, record in enumerate(day_records):
            # 生成唯一键和MD5
            only_key = f"{user_id}{date_str}{record['start_time']}{record['end_time']}"
            md5_hash = hashlib.md5()
            md5_hash.update(''.join(random.sample(string.ascii_letters + string.digits, 32)).encode('utf8'))
            md5_str = md5_hash.hexdigest()
            
            cursor.execute('''
                INSERT INTO time_details 
                (user_id, date_str, week_nums, category, second_category, 
                 start_time, end_time, during, description, only_key, md5)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                date_str,
                weekday + 1,  # 数据库中1=周日？需要确认，但暂时这样
                record['category'],
                '',
                record['start_time'],
                record['end_time'],
                record['duration'],
                record['description'],
                only_key,
                md5_str
            ))
            
    conn.commit()
    conn.close()
    
    print("示例数据插入完成！")
    print("""
    📊 已生成以下示例数据：
    - 时间范围：最近30天
    - 类别：工作、学习、运动、娱乐、睡觉、杂
    - 工作日：工作6-8小时，学习0.5-2小时，运动偶尔，娱乐1-2小时
    - 周末：工作较少，学习1-3小时，运动1-2小时，娱乐3-5小时
    
    💡 提示：这些数据用于演示系统功能，您可以在"记录时间"功能中添加真实数据。
    """)


if __name__ == "__main__":
    print("=" * 50)
    print("个人时间管理系统 - 数据库初始化")
    print("=" * 50)
    
    # 初始化数据库
    db_path = init_database()
    
    # 自动插入示例数据
    insert_sample_data()
    
    print("\n" + "=" * 50)
    print("初始化完成！")
    print(f"数据库位置: {db_path}")
    print("默认账号: admin / admin")
    print("=" * 50)
