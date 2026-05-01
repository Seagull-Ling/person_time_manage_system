#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time : 2024/01/01
# @Author : 
# @File : reminder_system.py
# @Software: PyCharm

import sys
import os
from datetime import datetime, timedelta
from threading import Thread, Lock
import time

from PyQt5.QtCore import QObject, pyqtSignal, QTimer
from PyQt5.QtWidgets import QMessageBox

# 添加工具路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import SqlTools, DateTools
import pandas as pd


class Reminder:
    """提醒数据类"""
    def __init__(self, reminder_id, title, message, reminder_type, 
                 remind_time, is_repeat=False, repeat_interval=0,
                 is_active=True, created_at=None):
        self.id = reminder_id
        self.title = title
        self.message = message
        self.reminder_type = reminder_type  # 'task', 'goal', 'schedule'
        self.remind_time = remind_time
        self.is_repeat = is_repeat
        self.repeat_interval = repeat_interval  # 分钟
        self.is_active = is_active
        self.created_at = created_at or datetime.now()
        self.triggered = False
        
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'message': self.message,
            'reminder_type': self.reminder_type,
            'remind_time': self.remind_time.strftime('%Y-%m-%d %H:%M:%S') if isinstance(self.remind_time, datetime) else self.remind_time,
            'is_repeat': self.is_repeat,
            'repeat_interval': self.repeat_interval,
            'is_active': self.is_active,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if isinstance(self.created_at, datetime) else self.created_at,
        }


class ReminderSystem(QObject):
    """提醒系统类"""
    reminder_triggered = pyqtSignal(object)  # 提醒触发信号
    goal_progress_updated = pyqtSignal(object)  # 目标进度更新信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.reminders = []
        self.goals = []
        self.lock = Lock()
        self.running = False
        
        # 计时器
        self.check_timer = QTimer()
        self.check_timer.timeout.connect(self.check_reminders)
        self.check_timer.start(60000)  # 每分钟检查一次
        
        # 历史数据缓存
        self.history_stats = None
        
    def add_reminder(self, title, message, reminder_type, remind_time,
                      is_repeat=False, repeat_interval=0):
        """添加提醒"""
        with self.lock:
            reminder_id = len(self.reminders) + 1
            reminder = Reminder(
                reminder_id=reminder_id,
                title=title,
                message=message,
                reminder_type=reminder_type,
                remind_time=remind_time,
                is_repeat=is_repeat,
                repeat_interval=repeat_interval
            )
            self.reminders.append(reminder)
            return reminder
            
    def remove_reminder(self, reminder_id):
        """移除提醒"""
        with self.lock:
            self.reminders = [r for r in self.reminders if r.id != reminder_id]
            
    def get_active_reminders(self):
        """获取活跃的提醒"""
        with self.lock:
            return [r for r in self.reminders if r.is_active]
            
    def check_reminders(self):
        """检查提醒"""
        now = datetime.now()
        
        with self.lock:
            for reminder in self.reminders:
                if not reminder.is_active or reminder.triggered:
                    continue
                    
                # 检查是否到了提醒时间
                if isinstance(reminder.remind_time, str):
                    remind_time = datetime.strptime(reminder.remind_time, '%Y-%m-%d %H:%M:%S')
                else:
                    remind_time = reminder.remind_time
                    
                time_diff = (remind_time - now).total_seconds()
                
                # 提醒时间已到（前后1分钟内）
                if -60 <= time_diff <= 60:
                    reminder.triggered = True
                    self.reminder_triggered.emit(reminder)
                    
                    # 如果是重复提醒，设置下次提醒时间
                    if reminder.is_repeat and reminder.repeat_interval > 0:
                        reminder.remind_time = remind_time + timedelta(minutes=reminder.repeat_interval)
                        reminder.triggered = False
                        
    def analyze_history_data(self, user_info, category='工作', lookback_days=30):
        """分析历史数据，计算平均耗时"""
        try:
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=lookback_days)).strftime('%Y-%m-%d')
            
            df = SqlTools.get_time_details_df(user_info.id, start_date, end_date)
            
            if df is None or len(df) == 0:
                return None
                
            # 筛选指定类别的数据
            category_df = df[df['category'] == category]
            
            if len(category_df) == 0:
                return None
                
            # 计算统计数据
            stats = {
                'category': category,
                'total_records': len(category_df),
                'avg_duration': category_df['during'].mean(),
                'min_duration': category_df['during'].min(),
                'max_duration': category_df['during'].max(),
                'median_duration': category_df['during'].median(),
                'total_duration': category_df['during'].sum(),
            }
            
            self.history_stats = stats
            return stats
            
        except Exception as e:
            print(f"Error analyzing history data: {e}")
            return None
            
    def predict_task_duration(self, user_info, category, description=''):
        """预测任务预计耗时"""
        stats = self.analyze_history_data(user_info, category)
        
        if stats is None:
            # 没有历史数据，返回默认值
            return {
                'predicted_minutes': 60,
                'confidence': 'low',
                'message': '没有历史数据，使用默认预计时间1小时'
            }
            
        # 使用中位数作为预测值
        predicted = int(stats['median_duration'])
        
        # 计算置信度
        confidence = 'high' if stats['total_records'] >= 10 else 'medium' if stats['total_records'] >= 5 else 'low'
        
        return {
            'predicted_minutes': predicted,
            'total_records': stats['total_records'],
            'avg_minutes': int(stats['avg_duration']),
            'min_minutes': int(stats['min_duration']),
            'max_minutes': int(stats['max_duration']),
            'confidence': confidence,
            'message': f'基于{stats["total_records"]}条历史记录预测'
        }
        
    def add_goal(self, goal):
        """添加目标"""
        with self.lock:
            self.goals.append(goal)
            
    def get_goals(self):
        """获取所有目标"""
        with self.lock:
            return list(self.goals)
            
    def check_goal_progress(self, user_info):
        """检查目标进度"""
        now = datetime.now()
        today_str = now.strftime('%Y-%m-%d')
        
        for goal in self.goals:
            if not goal.is_active:
                continue
                
            # 获取今日数据
            try:
                df = SqlTools.get_time_details_df(
                    user_info.id,
                    goal.start_date,
                    today_str
                )
                
                if df is None:
                    continue
                    
                # 计算进度
                category_df = df[df['category'] == goal.category]
                current_minutes = category_df['during'].sum()
                
                # 更新目标进度
                goal.current_minutes = current_minutes
                goal.progress_percent = min(100, (current_minutes / goal.target_minutes) * 100)
                
                # 检查是否落后
                if goal.check_behind():
                    # 触发落后提醒
                    reminder = Reminder(
                        reminder_id=0,
                        title=f'⚠️ 目标进度落后: {goal.name}',
                        message=f'目标"{goal.name}"当前进度为{goal.progress_percent:.1f}%，预计需要完成{goal.target_minutes}分钟，当前已完成{goal.current_minutes}分钟。请加快进度！',
                        reminder_type='goal',
                        remind_time=now
                    )
                    self.reminder_triggered.emit(reminder)
                    
                self.goal_progress_updated.emit(goal)
                
            except Exception as e:
                print(f"Error checking goal progress: {e}")
                
    def start(self):
        """启动提醒系统"""
        self.running = True
        
    def stop(self):
        """停止提醒系统"""
        self.running = False
        self.check_timer.stop()


class Goal:
    """目标类"""
    def __init__(self, goal_id, name, category, target_minutes, 
                 period_type='daily', start_date=None, end_date=None,
                 is_active=True):
        self.id = goal_id
        self.name = name
        self.category = category  # '工作', '学习', '运动'等
        self.target_minutes = target_minutes
        self.period_type = period_type  # 'daily', 'weekly', 'monthly'
        self.start_date = start_date or datetime.now().strftime('%Y-%m-%d')
        self.end_date = end_date
        self.is_active = is_active
        
        # 进度数据
        self.current_minutes = 0
        self.progress_percent = 0
        
    def get_remaining_minutes(self):
        """获取剩余分钟数"""
        return max(0, self.target_minutes - self.current_minutes)
        
    def is_completed(self):
        """检查是否完成"""
        return self.current_minutes >= self.target_minutes
        
    def check_behind(self):
        """检查是否落后进度"""
        now = datetime.now()
        
        if self.period_type == 'daily':
            # 每日目标：如果当前时间超过中午12点，进度低于50%则认为落后
            if now.hour >= 12 and self.progress_percent < 50:
                return True
            # 超过18点，进度低于75%
            if now.hour >= 18 and self.progress_percent < 75:
                return True
        elif self.period_type == 'weekly':
            # 每周目标：检查进度是否按时间比例
            weekday = now.weekday()  # 0=周一, 6=周日
            expected_progress = (weekday + 1) / 7 * 100
            if self.progress_percent < expected_progress * 0.7:
                return True
                
        return False
        
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'target_minutes': self.target_minutes,
            'period_type': self.period_type,
            'start_date': self.start_date,
            'end_date': self.end_date,
            'is_active': self.is_active,
            'current_minutes': self.current_minutes,
            'progress_percent': self.progress_percent,
        }
