#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time : 2024/01/01
# @Author : 
# @File : weekly_view.py
# @Software: PyCharm

import sys
import os
from datetime import datetime, timedelta

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QDateEdit, QGroupBox,
                             QScrollArea, QGridLayout, QFrame, QTableWidget,
                             QTableWidgetItem, QHeaderView, QSplitter, QComboBox)
from PyQt5.QtCore import Qt, QDate, pyqtSignal
from PyQt5.QtGui import QFont, QColor

# 添加工具路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import SqlTools, DateTools
import pandas as pd


class WeeklyView(QWidget):
    def __init__(self, user_info, parent=None):
        super().__init__(parent)
        self.user_info = user_info
        
        # 获取本周开始和结束日期
        self.current_date = datetime.now()
        self.week_start, self.week_end = DateTools.calc_week_begin_end_date(
            self.current_date.strftime('%Y-%m-%d')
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
        
        # 日期选择
        date_label = QLabel('选择周:')
        date_label.setFont(QFont('Arial', 12))
        control_layout.addWidget(date_label)
        
        self.week_start_edit = QDateEdit()
        self.week_start_edit.setCalendarPopup(True)
        self.week_start_edit.setDisplayFormat('yyyy-MM-dd')
        self.week_start_edit.setDate(QDate.fromString(self.week_start, 'yyyy-MM-dd'))
        self.week_start_edit.dateChanged.connect(self.on_week_start_changed)
        control_layout.addWidget(self.week_start_edit)
        
        control_layout.addWidget(QLabel(' 至 '))
        
        self.week_end_label = QLabel(self.week_end)
        self.week_end_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
        control_layout.addWidget(self.week_end_label)
        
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
        summary_group = QGroupBox('📊 本周统计摘要')
        summary_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 2px solid #3498db;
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
            ('🏃 运动次数', 'workout_count', '#27ae60'),
            ('🎮 娱乐次数', 'entertainment_count', '#9b59b6'),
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
            
            row = i // 2
            col = i % 2
            summary_layout.addWidget(card, row, col)
            
        layout.addWidget(summary_group)
        
        # 详细数据区域
        detail_group = QGroupBox('📈 详细数据')
        detail_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 2px solid #27ae60;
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
        
        detail_layout = QVBoxLayout(detail_group)
        
        # 数据表格
        self.data_table = QTableWidget()
        self.data_table.setStyleSheet("""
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
        headers = ['日期', '类别', '开始时间', '结束时间', '时长(分钟)', '描述']
        self.data_table.setColumnCount(len(headers))
        self.data_table.setHorizontalHeaderLabels(headers)
        self.data_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        detail_layout.addWidget(self.data_table)
        layout.addWidget(detail_group)
        
        # 各类时间汇总
        category_group = QGroupBox('⏱️ 各类时间汇总')
        category_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 2px solid #9b59b6;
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
        
        category_layout = QVBoxLayout(category_group)
        
        self.category_table = QTableWidget()
        self.category_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
                gridline-color: #f0f0f0;
            }
            QHeaderView::section {
                background-color: #9b59b6;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QTableWidget::item:selected {
                background-color: #9b59b6;
                color: white;
            }
        """)
        
        category_headers = ['类别', '总时长(小时)', '记录次数', '平均时长(分钟)']
        self.category_table.setColumnCount(len(category_headers))
        self.category_table.setHorizontalHeaderLabels(category_headers)
        self.category_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        category_layout.addWidget(self.category_table)
        layout.addWidget(category_group)
        
    def on_week_start_changed(self, date):
        """周开始日期改变"""
        date_str = date.toString('yyyy-MM-dd')
        self.week_start, self.week_end = DateTools.calc_week_begin_end_date(date_str)
        self.week_end_label.setText(self.week_end)
        self.load_data()
        
    def load_data(self):
        """加载数据"""
        try:
            # 获取时间明细数据
            df = SqlTools.get_time_details_df(
                self.user_info.id,
                self.week_start,
                self.week_end
            )
            
            if df is None or len(df) == 0:
                self.show_empty_data()
                return
            
            # 统计数据
            working = df[df['category'] == '工作']['during'].sum()
            study = df[df['category'] == '学习']['during'].sum()
            workout = len(df[df['category'] == '运动'])
            entertainment = len(df[df['category'] == '娱乐'])
            
            # 更新统计标签
            self.stat_labels['working_tomato'].setText(str(int(working / 30)))
            self.stat_labels['study_tomato'].setText(str(int(study / 30)))
            self.stat_labels['workout_count'].setText(str(workout))
            self.stat_labels['entertainment_count'].setText(str(entertainment))
            
            # 填充详细表格
            self.data_table.setRowCount(len(df))
            for i, (_, row) in enumerate(df.iterrows()):
                self.data_table.setItem(i, 0, QTableWidgetItem(str(row['date_str'])))
                self.data_table.setItem(i, 1, QTableWidgetItem(str(row['category'])))
                self.data_table.setItem(i, 2, QTableWidgetItem(str(row['start_time'])))
                self.data_table.setItem(i, 3, QTableWidgetItem(str(row['end_time'])))
                self.data_table.setItem(i, 4, QTableWidgetItem(str(row['during'])))
                self.data_table.setItem(i, 5, QTableWidgetItem(str(row['description'])))
            
            # 统计各类别数据
            category_stats = df.groupby('category').agg({
                'during': ['sum', 'count', 'mean']
            }).round(2)
            
            self.category_table.setRowCount(len(category_stats))
            for i, (category, row) in enumerate(category_stats.iterrows()):
                self.category_table.setItem(i, 0, QTableWidgetItem(str(category)))
                self.category_table.setItem(i, 1, QTableWidgetItem(f"{row[('during', 'sum')]/60:.2f}"))
                self.category_table.setItem(i, 2, QTableWidgetItem(str(int(row[('during', 'count')]))))
                self.category_table.setItem(i, 3, QTableWidgetItem(f"{row[('during', 'mean')]:.2f}"))
                
        except Exception as e:
            print(f"Error loading data: {e}")
            self.show_empty_data()
            
    def show_empty_data(self):
        """显示空数据状态"""
        # 清空统计
        for key in self.stat_labels:
            self.stat_labels[key].setText('--')
            
        # 清空表格
        self.data_table.setRowCount(0)
        self.category_table.setRowCount(0)
        
    def refresh(self):
        """刷新数据"""
        self.load_data()
