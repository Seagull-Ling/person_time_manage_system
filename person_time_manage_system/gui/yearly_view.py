#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time : 2024/01/01
# @Author : 
# @File : yearly_view.py
# @Software: PyCharm

import sys
import os
from datetime import datetime

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QSpinBox, QGroupBox,
                             QGridLayout, QFrame, QTableWidget, QTableWidgetItem,
                             QHeaderView)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

# 添加工具路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import SqlTools, DateTools
import pandas as pd


class YearlyView(QWidget):
    def __init__(self, user_info, parent=None):
        super().__init__(parent)
        self.user_info = user_info
        
        # 获取本年开始和结束日期
        self.current_year = datetime.now().year
        self.year_start, self.year_end = DateTools.calc_year_begin_end_date(
            str(self.current_year)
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
        
        # 年份选择
        year_label = QLabel('选择年份:')
        year_label.setFont(QFont('Arial', 12))
        control_layout.addWidget(year_label)
        
        self.year_spin = QSpinBox()
        self.year_spin.setRange(2000, 2099)
        self.year_spin.setValue(self.current_year)
        self.year_spin.setStyleSheet("""
            QSpinBox {
                font-size: 16px;
                padding: 8px;
                border: 2px solid #3498db;
                border-radius: 4px;
            }
        """)
        self.year_spin.valueChanged.connect(self.on_year_changed)
        control_layout.addWidget(self.year_spin)
        
        control_layout.addWidget(QLabel(' (')),
        self.date_range_label = QLabel(f'{self.year_start} 至 {self.year_end})')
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
        summary_group = QGroupBox('📊 本年统计摘要')
        summary_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 2px solid #8e44ad;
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
            ('🍅 工作番茄数', 'working_tomato', '#e74c3c'),
            ('📚 学习番茄数', 'study_tomato', '#3498db'),
            ('🏃 运动总次数', 'workout_count', '#27ae60'),
            ('⏱️ 运动总时长', 'workout_hours', '#16a085'),
            ('🎮 娱乐总次数', 'entertainment_count', '#9b59b6'),
            ('😴 睡眠总时长', 'sleep_hours', '#34495e'),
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
        
        # 每月统计表格
        monthly_group = QGroupBox('📈 每月统计详情')
        monthly_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 2px solid #d35400;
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
        
        monthly_layout = QVBoxLayout(monthly_group)
        
        self.monthly_table = QTableWidget()
        self.monthly_table.setStyleSheet("""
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
        headers = ['月份', '工作(小时)', '学习(小时)', '运动(次数)', '娱乐(次数)', '总计(小时)']
        self.monthly_table.setColumnCount(len(headers))
        self.monthly_table.setHorizontalHeaderLabels(headers)
        self.monthly_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        monthly_layout.addWidget(self.monthly_table)
        layout.addWidget(monthly_group)
        
    def on_year_changed(self, year):
        """年份改变"""
        self.current_year = year
        self.year_start, self.year_end = DateTools.calc_year_begin_end_date(str(year))
        self.date_range_label.setText(f'{self.year_start} 至 {self.year_end})')
        self.load_data()
        
    def load_data(self):
        """加载数据"""
        try:
            # 获取时间明细数据
            df = SqlTools.get_time_details_df(
                self.user_info.id,
                self.year_start,
                self.year_end
            )
            
            if df is None or len(df) == 0:
                self.show_empty_data()
                return
            
            # 统计数据
            working = df[df['category'] == '工作']['during'].sum()
            study = df[df['category'] == '学习']['during'].sum()
            workout = len(df[df['category'] == '运动'])
            workout_during = df[df['category'] == '运动']['during'].sum()
            entertainment = len(df[df['category'] == '娱乐'])
            sleep_during = df[df['category'] == '睡觉']['during'].sum()
            
            # 更新统计标签
            self.stat_labels['working_tomato'].setText(str(int(working / 30)))
            self.stat_labels['study_tomato'].setText(str(int(study / 30)))
            self.stat_labels['workout_count'].setText(str(workout))
            self.stat_labels['workout_hours'].setText(f'{workout_during/60:.1f}')
            self.stat_labels['entertainment_count'].setText(str(entertainment))
            self.stat_labels['sleep_hours'].setText(f'{sleep_during/60:.1f}')
            
            # 统计每月数据
            df['month'] = df['date_str'].str[:7]
            monthly_stats = df.groupby('month').agg({
                'during': ['sum'],
                'category': lambda x: dict(zip(x, df.loc[x.index, 'during']))
            })
            
            # 填充表格
            month_names = ['一月', '二月', '三月', '四月', '五月', '六月',
                          '七月', '八月', '九月', '十月', '十一月', '十二月']
            
            self.monthly_table.setRowCount(12)
            for i in range(12):
                month_str = f'{self.current_year}-{i+1:02d}'
                
                working_hours = 0
                study_hours = 0
                workout_count = 0
                entertainment_count = 0
                total_hours = 0
                
                if month_str in df['month'].values:
                    month_df = df[df['month'] == month_str]
                    working_hours = month_df[month_df['category'] == '工作']['during'].sum() / 60
                    study_hours = month_df[month_df['category'] == '学习']['during'].sum() / 60
                    workout_count = len(month_df[month_df['category'] == '运动'])
                    entertainment_count = len(month_df[month_df['category'] == '娱乐'])
                    total_hours = month_df['during'].sum() / 60
                
                self.monthly_table.setItem(i, 0, QTableWidgetItem(month_names[i]))
                self.monthly_table.setItem(i, 1, QTableWidgetItem(f"{working_hours:.2f}"))
                self.monthly_table.setItem(i, 2, QTableWidgetItem(f"{study_hours:.2f}"))
                self.monthly_table.setItem(i, 3, QTableWidgetItem(str(workout_count)))
                self.monthly_table.setItem(i, 4, QTableWidgetItem(str(entertainment_count)))
                self.monthly_table.setItem(i, 5, QTableWidgetItem(f"{total_hours:.2f}"))
                
        except Exception as e:
            print(f"Error loading data: {e}")
            self.show_empty_data()
            
    def show_empty_data(self):
        """显示空数据状态"""
        # 清空统计
        for key in self.stat_labels:
            self.stat_labels[key].setText('--')
            
        # 清空表格
        self.monthly_table.setRowCount(0)
        
    def refresh(self):
        """刷新数据"""
        self.load_data()
