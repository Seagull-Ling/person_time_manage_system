#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time : 2024/01/01
# @Author : 
# @File : monthly_view.py
# @Software: PyCharm

import sys
import os
from datetime import datetime, timedelta

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QDateEdit, QGroupBox,
                             QGridLayout, QFrame, QTableWidget, QTableWidgetItem,
                             QHeaderView)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont

# 添加工具路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import SqlTools, DateTools
import pandas as pd


class MonthlyView(QWidget):
    def __init__(self, user_info, parent=None):
        super().__init__(parent)
        self.user_info = user_info
        
        # 获取本月开始和结束日期
        self.current_date = datetime.now()
        self.month_start, self.month_end = DateTools.calc_month_begin_end_date(
            self.current_date.strftime('%Y-%m')
        )
        
        self.setup_ui()
        self.load_data()
        
    def setup_ui(self):
        """设置UI界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 顶部控制栏
        control_layout = QHBoxLayout()
        
        # 月份选择
        date_label = QLabel('选择月份:')
        date_label.setFont(QFont('Arial', 12))
        control_layout.addWidget(date_label)
        
        self.month_edit = QDateEdit()
        self.month_edit.setCalendarPopup(True)
        self.month_edit.setDisplayFormat('yyyy-MM')
        self.month_edit.setDate(QDate(self.current_date.year, self.current_date.month, 1))
        self.month_edit.dateChanged.connect(self.on_month_changed)
        control_layout.addWidget(self.month_edit)
        
        control_layout.addWidget(QLabel(' (')),
        self.date_range_label = QLabel(f'{self.month_start} 至 {self.month_end})')
        self.date_range_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
        control_layout.addWidget(self.date_range_label)
        
        control_layout.addStretch()
        
        # 刷新按钮
        refresh_btn = QPushButton('🔄 刷新')
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 4px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        refresh_btn.clicked.connect(self.refresh)
        control_layout.addWidget(refresh_btn)
        
        layout.addLayout(control_layout)
        
        # 统计摘要区域
        summary_group = QGroupBox('📊 本月统计摘要')
        summary_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 2px solid #e67e22;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                color: #2c3e50;
            }
        """)
        
        summary_layout = QGridLayout(summary_group)
        summary_layout.setSpacing(15)
        
        # 统计卡片
        stats = [
            ('🍅 工作总番茄数', 'working_tomato', '#e74c3c'),
            ('📚 学习总番茄数', 'study_tomato', '#3498db'),
            ('🏃 运动总次数', 'workout_count', '#27ae60'),
            ('🎮 娱乐总次数', 'entertainment_count', '#9b59b6'),
            ('📅 已过天数', 'days_passed', '#f39c12'),
            ('⏰ 活跃时长占比', 'active_ratio', '#1abc9c'),
        ]
        
        self.stat_labels = {}
        for i, (title, key, color) in enumerate(stats):
            card = QFrame()
            card.setStyleSheet(f"""
                QFrame {{
                    background-color: {color};
                    border-radius: 8px;
                    border: none;
                }}
            """)
            
            card_layout = QVBoxLayout(card)
            
            title_label = QLabel(title)
            title_label.setStyleSheet("color: white; font-size: 12px; font-weight: bold;")
            title_label.setAlignment(Qt.AlignCenter)
            card_layout.addWidget(title_label)
            
            value_label = QLabel('--')
            value_label.setStyleSheet("color: white; font-size: 24px; font-weight: bold;")
            value_label.setAlignment(Qt.AlignCenter)
            card_layout.addWidget(value_label)
            
            self.stat_labels[key] = value_label
            
            row = i // 3
            col = i % 3
            summary_layout.addWidget(card, row, col)
            
        layout.addWidget(summary_group)
        
        # 每日统计表格
        daily_group = QGroupBox('📈 每日统计详情')
        daily_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 2px solid #16a085;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                color: #2c3e50;
            }
        """)
        
        daily_layout = QVBoxLayout(daily_group)
        
        self.daily_table = QTableWidget()
        self.daily_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
                gridline-color: #f0f0f0;
            }
            QHeaderView::section {
                background-color: #34495e;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QTableWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
        """)
        
        # 设置列
        headers = ['日期', '工作(小时)', '学习(小时)', '运动(次数)', '娱乐(次数)', '总计(小时)']
        self.daily_table.setColumnCount(len(headers))
        self.daily_table.setHorizontalHeaderLabels(headers)
        self.daily_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        daily_layout.addWidget(self.daily_table)
        layout.addWidget(daily_group)
        
    def on_month_changed(self, date):
        """月份改变"""
        month_str = date.toString('yyyy-MM')
        self.month_start, self.month_end = DateTools.calc_month_begin_end_date(month_str)
        self.date_range_label.setText(f'{self.month_start} 至 {self.month_end})')
        self.load_data()
        
    def load_data(self):
        """加载数据"""
        try:
            # 获取时间明细数据
            df = SqlTools.get_time_details_df(
                self.user_info.id,
                self.month_start,
                self.month_end
            )
            
            if df is None or len(df) == 0:
                self.show_empty_data()
                return
            
            # 统计数据
            working = df[df['category'] == '工作']['during'].sum()
            study = df[df['category'] == '学习']['during'].sum()
            workout = len(df[df['category'] == '运动'])
            entertainment = len(df[df['category'] == '娱乐'])
            
            # 计算已过天数
            today = datetime.now().strftime('%Y-%m-%d')
            if today >= self.month_start and today <= self.month_end:
                start = datetime.strptime(self.month_start, '%Y-%m-%d')
                end = datetime.now()
                days_passed = (end - start).days + 1
            else:
                start = datetime.strptime(self.month_start, '%Y-%m-%d')
                end = datetime.strptime(self.month_end, '%Y-%m-%d')
                days_passed = (end - start).days + 1
            
            # 计算活跃时长占比（排除睡眠和杂项）
            total_during = df['during'].sum()
            sleep_during = df[df['category'] == '睡觉']['during'].sum()
            other_during = df[df['category'] == '杂']['during'].sum()
            active_during = total_during - sleep_during - other_during
            active_ratio = (active_during / total_during * 100) if total_during > 0 else 0
            
            # 更新统计标签
            self.stat_labels['working_tomato'].setText(str(int(working / 30)))
            self.stat_labels['study_tomato'].setText(str(int(study / 30)))
            self.stat_labels['workout_count'].setText(str(workout))
            self.stat_labels['entertainment_count'].setText(str(entertainment))
            self.stat_labels['days_passed'].setText(str(days_passed))
            self.stat_labels['active_ratio'].setText(f'{active_ratio:.1f}%')
            
            # 统计每日数据
            daily_stats = df.groupby('date_str').agg({
                'category': lambda x: dict(zip(x, df.loc[x.index, 'during']))
            })
            
            # 创建日期范围
            start = datetime.strptime(self.month_start, '%Y-%m-%d')
            end = datetime.strptime(self.month_end, '%Y-%m-%d')
            
            daily_data = []
            current = start
            while current <= end:
                date_str = current.strftime('%Y-%m-%d')
                day_data = {
                    'date': date_str,
                    'working': 0,
                    'study': 0,
                    'workout': 0,
                    'entertainment': 0,
                    'total': 0
                }
                
                if date_str in df['date_str'].values:
                    day_df = df[df['date_str'] == date_str]
                    day_data['working'] = day_df[day_df['category'] == '工作']['during'].sum() / 60
                    day_data['study'] = day_df[day_df['category'] == '学习']['during'].sum() / 60
                    day_data['workout'] = len(day_df[day_df['category'] == '运动'])
                    day_data['entertainment'] = len(day_df[day_df['category'] == '娱乐'])
                    day_data['total'] = day_df['during'].sum() / 60
                
                daily_data.append(day_data)
                current += timedelta(days=1)
            
            # 填充表格
            self.daily_table.setRowCount(len(daily_data))
            for i, data in enumerate(daily_data):
                self.daily_table.setItem(i, 0, QTableWidgetItem(data['date']))
                self.daily_table.setItem(i, 1, QTableWidgetItem(f"{data['working']:.2f}"))
                self.daily_table.setItem(i, 2, QTableWidgetItem(f"{data['study']:.2f}"))
                self.daily_table.setItem(i, 3, QTableWidgetItem(str(data['workout'])))
                self.daily_table.setItem(i, 4, QTableWidgetItem(str(data['entertainment'])))
                self.daily_table.setItem(i, 5, QTableWidgetItem(f"{data['total']:.2f}"))
                
        except Exception as e:
            print(f"Error loading data: {e}")
            self.show_empty_data()
            
    def show_empty_data(self):
        """显示空数据状态"""
        # 清空统计
        for key in self.stat_labels:
            self.stat_labels[key].setText('--')
            
        # 清空表格
        self.daily_table.setRowCount(0)
        
    def refresh(self):
        """刷新数据"""
        self.load_data()
