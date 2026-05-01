#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time : 2024/01/01
# @Author : 
# @File : planning_module.py
# @Software: PyCharm

import sys
import os
from datetime import datetime, timedelta

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QGroupBox, QFormLayout,
                             QLineEdit, QSpinBox, QComboBox, QListWidget,
                             QListWidgetItem, QSplitter, QFrame, QMessageBox,
                             QDialog, QProgressBar, QDateEdit, QCheckBox,
                             QScrollArea, QGridLayout, QTabWidget)
from PyQt5.QtCore import Qt, QDate, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QPalette

# 添加工具路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.reminder_system import Goal
from tools import SqlTools, DateTools
import pandas as pd


class PlanningModule(QWidget):
    """规划模块"""
    
    progress_updated = pyqtSignal(object)
    
    def __init__(self, user_info, reminder_system, parent=None):
        super().__init__(parent)
        self.user_info = user_info
        self.reminder_system = reminder_system
        
        self.goals = []
        self.goal_id_counter = 1
        
        self.setup_ui()
        self.load_sample_goals()
        self.connect_signals()
        
    def setup_ui(self):
        """设置UI界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_label = QLabel('🎯 时间目标规划')
        title_label.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 标签页
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: 2px solid #3498db;
                border-radius: 8px;
            }
            QTabBar::tab {
                background-color: #ecf0f1;
                border: 1px solid #bdc3c7;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                padding: 10px 20px;
                font-size: 14px;
            }
            QTabBar::tab:selected {
                background-color: #3498db;
                color: white;
            }
            QTabBar::tab:hover {
                background-color: #2980b9;
                color: white;
            }
        """)
        
        # 目标管理标签页
        goal_management_widget = self.create_goal_management_tab()
        self.tab_widget.addTab(goal_management_widget, '📋 目标管理')
        
        # 进度跟踪标签页
        progress_widget = self.create_progress_tab()
        self.tab_widget.addTab(progress_widget, '📊 进度跟踪')
        
        # 统计分析标签页
        stats_widget = self.create_stats_tab()
        self.tab_widget.addTab(stats_widget, '📈 统计分析')
        
        layout.addWidget(self.tab_widget)
        
    def create_goal_management_tab(self):
        """创建目标管理标签页"""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setSpacing(10)
        
        # 左侧：目标列表
        list_group = QGroupBox('当前目标列表')
        list_group.setStyleSheet("""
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
        
        list_layout = QVBoxLayout(list_group)
        
        self.goal_list = QListWidget()
        self.goal_list.setStyleSheet("""
            QListWidget {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QListWidget::item {
                padding: 15px;
                border-bottom: 1px solid #f0f0f0;
            }
            QListWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            QListWidget::item:hover {
                background-color: #ecf0f1;
            }
        """)
        list_layout.addWidget(self.goal_list)
        
        # 列表操作按钮
        list_btn_layout = QHBoxLayout()
        
        add_btn = QPushButton('➕ 添加目标')
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 4px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
        add_btn.clicked.connect(self.show_add_goal_dialog)
        list_btn_layout.addWidget(add_btn)
        
        edit_btn = QPushButton('✏️ 编辑')
        edit_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 4px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        edit_btn.clicked.connect(self.edit_goal)
        list_btn_layout.addWidget(edit_btn)
        
        delete_btn = QPushButton('🗑️ 删除')
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 4px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        delete_btn.clicked.connect(self.delete_goal)
        list_btn_layout.addWidget(delete_btn)
        
        list_layout.addLayout(list_btn_layout)
        
        layout.addWidget(list_group)
        
        # 右侧：目标详情
        detail_group = QGroupBox('目标详情')
        detail_group.setStyleSheet("""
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
        
        self.detail_layout = QVBoxLayout(detail_group)
        
        self.detail_label = QLabel('选择一个目标查看详情')
        self.detail_label.setStyleSheet("""
            QLabel {
                background-color: white;
                padding: 20px;
                border-radius: 4px;
                border: 1px solid #ddd;
                color: #7f8c8d;
                font-size: 14px;
            }
        """)
        self.detail_label.setAlignment(Qt.AlignCenter)
        self.detail_layout.addWidget(self.detail_label)
        
        layout.addWidget(detail_group)
        
        return widget
        
    def create_progress_tab(self):
        """创建进度跟踪标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # 今日概览
        today_group = QGroupBox('📅 今日目标进度')
        today_group.setStyleSheet("""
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
        
        today_layout = QVBoxLayout(today_group)
        
        # 进度卡片区域
        self.progress_scroll = QScrollArea()
        self.progress_scroll.setWidgetResizable(True)
        self.progress_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)
        
        self.progress_container = QWidget()
        self.progress_layout = QVBoxLayout(self.progress_container)
        self.progress_layout.setSpacing(10)
        self.progress_scroll.setWidget(self.progress_container)
        
        today_layout.addWidget(self.progress_scroll)
        layout.addWidget(today_group)
        
        # 快速操作
        action_group = QGroupBox('⚡ 快速操作')
        action_group.setStyleSheet("""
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
        
        action_layout = QHBoxLayout(action_group)
        
        refresh_btn = QPushButton('🔄 刷新进度')
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 12px 25px;
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        refresh_btn.clicked.connect(self.refresh_progress)
        action_layout.addWidget(refresh_btn)
        
        add_record_btn = QPushButton('📝 记录时间')
        add_record_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 12px 25px;
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
        add_record_btn.clicked.connect(self.add_time_record)
        action_layout.addWidget(add_record_btn)
        
        check_btn = QPushButton('⚠️ 检查落后')
        check_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 12px 25px;
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        check_btn.clicked.connect(self.check_behind_goals)
        action_layout.addWidget(check_btn)
        
        action_layout.addStretch()
        layout.addWidget(action_group)
        
        return widget
        
    def create_stats_tab(self):
        """创建统计分析标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # 完成率统计
        stats_group = QGroupBox('📊 目标完成统计')
        stats_group.setStyleSheet("""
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
        
        stats_layout = QVBoxLayout(stats_group)
        
        self.stats_label = QLabel('点击"刷新统计"查看目标完成情况分析')
        self.stats_label.setStyleSheet("""
            QLabel {
                background-color: white;
                padding: 30px;
                border-radius: 4px;
                border: 1px solid #ddd;
                color: #7f8c8d;
                font-size: 16px;
            }
        """)
        self.stats_label.setAlignment(Qt.AlignCenter)
        self.stats_label.setWordWrap(True)
        stats_layout.addWidget(self.stats_label)
        
        refresh_stats_btn = QPushButton('🔄 刷新统计')
        refresh_stats_btn.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                border: none;
                padding: 12px 30px;
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        refresh_stats_btn.clicked.connect(self.refresh_stats)
        stats_layout.addWidget(refresh_stats_btn)
        
        layout.addWidget(stats_group)
        
        return widget
        
    def load_sample_goals(self):
        """加载示例目标"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        # 创建一些示例目标
        sample_goals = [
            {
                'name': '每日学习目标',
                'category': '学习',
                'target_minutes': 120,
                'period_type': 'daily'
            },
            {
                'name': '每日工作目标',
                'category': '工作',
                'target_minutes': 360,
                'period_type': 'daily'
            },
            {
                'name': '每周运动目标',
                'category': '运动',
                'target_minutes': 180,
                'period_type': 'weekly'
            },
        ]
        
        for goal_data in sample_goals:
            goal = Goal(
                goal_id=self.goal_id_counter,
                name=goal_data['name'],
                category=goal_data['category'],
                target_minutes=goal_data['target_minutes'],
                period_type=goal_data['period_type'],
                start_date=today
            )
            self.goals.append(goal)
            self.reminder_system.add_goal(goal)
            self.goal_id_counter += 1
            
        self.refresh_goal_list()
        
    def connect_signals(self):
        """连接信号"""
        self.goal_list.currentRowChanged.connect(self.show_goal_detail)
        self.reminder_system.goal_progress_updated.connect(self.on_goal_progress_updated)
        
    def refresh_goal_list(self):
        """刷新目标列表"""
        self.goal_list.clear()
        
        for goal in self.goals:
            status = '✅ 已完成' if goal.is_completed() else '⏳ 进行中'
            item_text = f"🎯 {goal.name}\n   📊 进度: {goal.progress_percent:.1f}% ({goal.current_minutes}/{goal.target_minutes}分钟)\n   📅 {goal.period_type} | {status}"
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, goal.id)
            self.goal_list.addItem(item)
            
    def show_goal_detail(self, index):
        """显示目标详情"""
        if index < 0 or index >= len(self.goals):
            return
            
        goal = self.goals[index]
        
        # 计算状态
        if goal.is_completed():
            status = '✅ 已完成'
            status_color = '#27ae60'
        elif goal.check_behind():
            status = '⚠️ 进度落后'
            status_color = '#e74c3c'
        else:
            status = '⏳ 进行中'
            status_color = '#3498db'
            
        remaining = goal.get_remaining_minutes()
        
        detail_html = f"""
        <div style="padding: 10px;">
            <h2 style="color: #2c3e50; margin-bottom: 20px;">{goal.name}</h2>
            
            <table style="width: 100%; border-collapse: collapse;">
                <tr>
                    <td style="padding: 10px; border-bottom: 1px solid #ecf0f1;"><b>类别:</b></td>
                    <td style="padding: 10px; border-bottom: 1px solid #ecf0f1;">{goal.category}</td>
                </tr>
                <tr>
                    <td style="padding: 10px; border-bottom: 1px solid #ecf0f1;"><b>目标时间:</b></td>
                    <td style="padding: 10px; border-bottom: 1px solid #ecf0f1;">{goal.target_minutes} 分钟 ({goal.target_minutes/60:.1f} 小时)</td>
                </tr>
                <tr>
                    <td style="padding: 10px; border-bottom: 1px solid #ecf0f1;"><b>当前进度:</b></td>
                    <td style="padding: 10px; border-bottom: 1px solid #ecf0f1;">{goal.current_minutes} 分钟 ({goal.progress_percent:.1f}%)</td>
                </tr>
                <tr>
                    <td style="padding: 10px; border-bottom: 1px solid #ecf0f1;"><b>剩余时间:</b></td>
                    <td style="padding: 10px; border-bottom: 1px solid #ecf0f1;">{remaining} 分钟</td>
                </tr>
                <tr>
                    <td style="padding: 10px; border-bottom: 1px solid #ecf0f1;"><b>周期类型:</b></td>
                    <td style="padding: 10px; border-bottom: 1px solid #ecf0f1;">{goal.period_type}</td>
                </tr>
                <tr>
                    <td style="padding: 10px; border-bottom: 1px solid #ecf0f1;"><b>开始日期:</b></td>
                    <td style="padding: 10px; border-bottom: 1px solid #ecf0f1;">{goal.start_date}</td>
                </tr>
                <tr>
                    <td style="padding: 10px;"><b>状态:</b></td>
                    <td style="padding: 10px; color: {status_color}; font-weight: bold;">{status}</td>
                </tr>
            </table>
        </div>
        """
        
        self.detail_label.setText(detail_html)
        self.detail_label.setStyleSheet("""
            QLabel {
                background-color: white;
                padding: 10px;
                border-radius: 4px;
                border: 1px solid #ddd;
            }
        """)
        
    def show_add_goal_dialog(self):
        """显示添加目标对话框"""
        dialog = AddGoalDialog(self)
        if dialog.exec_():
            # 获取数据
            name = dialog.name_edit.text().strip()
            category = dialog.category_combo.currentText()
            target_minutes = dialog.target_spin.value()
            period_type = dialog.period_combo.currentText()
            
            # 创建目标
            today = datetime.now().strftime('%Y-%m-%d')
            goal = Goal(
                goal_id=self.goal_id_counter,
                name=name,
                category=category,
                target_minutes=target_minutes,
                period_type=period_type,
                start_date=today
            )
            
            self.goals.append(goal)
            self.reminder_system.add_goal(goal)
            self.goal_id_counter += 1
            
            self.refresh_goal_list()
            QMessageBox.information(self, '成功', '目标已添加！')
            
    def edit_goal(self):
        """编辑目标"""
        current_item = self.goal_list.currentItem()
        if current_item is None:
            QMessageBox.warning(self, '提示', '请选择要编辑的目标！')
            return
            
        goal_id = current_item.data(Qt.UserRole)
        goal = next((g for g in self.goals if g.id == goal_id), None)
        
        if goal is None:
            return
            
        # 简单实现：显示提示
        QMessageBox.information(self, '提示', '编辑功能开发中...\n当前目标信息:\n\n'
            f'名称: {goal.name}\n'
            f'类别: {goal.category}\n'
            f'目标: {goal.target_minutes}分钟\n'
            f'当前: {goal.current_minutes}分钟')
            
    def delete_goal(self):
        """删除目标"""
        current_item = self.goal_list.currentItem()
        if current_item is None:
            QMessageBox.warning(self, '提示', '请选择要删除的目标！')
            return
            
        goal_id = current_item.data(Qt.UserRole)
        
        reply = QMessageBox.question(
            self,
            '确认删除',
            '确定要删除这个目标吗？',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.goals = [g for g in self.goals if g.id != goal_id]
            self.refresh_goal_list()
            QMessageBox.information(self, '成功', '目标已删除！')
            
    def refresh_progress(self):
        """刷新进度"""
        # 清除现有进度卡片
        for i in reversed(range(self.progress_layout.count())):
            self.progress_layout.itemAt(i).widget().setParent(None)
            
        if len(self.goals) == 0:
            no_goal_label = QLabel('还没有设置任何目标，请先添加目标')
            no_goal_label.setStyleSheet("""
                QLabel {
                    background-color: white;
                    padding: 30px;
                    border-radius: 8px;
                    border: 1px solid #ddd;
                    color: #7f8c8d;
                    font-size: 16px;
                }
            """)
            no_goal_label.setAlignment(Qt.AlignCenter)
            self.progress_layout.addWidget(no_goal_label)
            return
            
        # 更新每个目标的进度
        today_str = datetime.now().strftime('%Y-%m-%d')
        
        for goal in self.goals:
            try:
                # 获取数据
                df = SqlTools.get_time_details_df(
                    self.user_info.id,
                    goal.start_date,
                    today_str
                )
                
                if df is not None and len(df) > 0:
                    category_df = df[df['category'] == goal.category]
                    goal.current_minutes = category_df['during'].sum()
                    goal.progress_percent = min(100, (goal.current_minutes / goal.target_minutes) * 100)
                    
            except Exception as e:
                print(f"Error updating goal progress: {e}")
                
            # 创建进度卡片
            card = self.create_progress_card(goal)
            self.progress_layout.addWidget(card)
            
        self.progress_layout.addStretch()
        
    def create_progress_card(self, goal):
        """创建进度卡片"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 2px solid #bdc3c7;
            }
        """)
        
        # 确定状态颜色
        if goal.is_completed():
            status_color = '#27ae60'
            status_text = '✅ 已完成'
        elif goal.check_behind():
            status_color = '#e74c3c'
            status_text = '⚠️ 进度落后'
        else:
            status_color = '#3498db'
            status_text = '⏳ 进行中'
            
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 8px;
                border: 2px solid {status_color};
            }}
        """)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题行
        title_layout = QHBoxLayout()
        
        name_label = QLabel(f'🎯 {goal.name}')
        name_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
        title_layout.addWidget(name_label)
        
        title_layout.addStretch()
        
        category_label = QLabel(f'[{goal.category}]')
        category_label.setStyleSheet(f"""
            QLabel {{
                font-size: 13px;
                color: {status_color};
                font-weight: bold;
            }}
        """)
        title_layout.addWidget(category_label)
        
        status_label = QLabel(status_text)
        status_label.setStyleSheet(f"""
            QLabel {{
                font-size: 13px;
                color: {status_color};
                font-weight: bold;
                background-color: {status_color}20;
                padding: 5px 10px;
                border-radius: 4px;
            }}
        """)
        title_layout.addWidget(status_label)
        
        layout.addLayout(title_layout)
        
        # 进度条
        progress_bar = QProgressBar()
        progress_bar.setRange(0, 100)
        progress_bar.setValue(int(goal.progress_percent))
        progress_bar.setTextVisible(True)
        progress_bar.setFormat(f'{goal.current_minutes}/{goal.target_minutes}分钟 ({goal.progress_percent:.1f}%)')
        progress_bar.setStyleSheet(f"""
            QProgressBar {{
                border: none;
                border-radius: 5px;
                background-color: #ecf0f1;
                text-align: center;
                font-size: 13px;
                font-weight: bold;
            }}
            QProgressBar::chunk {{
                background-color: {status_color};
                border-radius: 5px;
            }}
        """)
        progress_bar.setMinimumHeight(30)
        layout.addWidget(progress_bar)
        
        # 详细信息
        info_layout = QHBoxLayout()
        
        remaining = goal.get_remaining_minutes()
        info_label = QLabel(f'📊 剩余: {remaining}分钟 | 📅 周期: {goal.period_type}')
        info_label.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 12px;
            }
        """)
        info_layout.addWidget(info_label)
        
        info_layout.addStretch()
        
        layout.addLayout(info_layout)
        
        return card
        
    def add_time_record(self):
        """添加时间记录"""
        # 从主窗口打开记录对话框
        from gui.time_record_dialog import TimeRecordDialog
        dialog = TimeRecordDialog(self.user_info, self)
        if dialog.exec_():
            self.refresh_progress()
            self.refresh_goal_list()
            
    def check_behind_goals(self):
        """检查落后的目标"""
        behind_goals = []
        
        for goal in self.goals:
            if not goal.is_completed() and goal.check_behind():
                behind_goals.append(goal)
                
        if len(behind_goals) == 0:
            QMessageBox.information(self, '检查结果', '✅ 所有目标进度正常！')
        else:
            # 显示落后的目标
            message = '⚠️ 发现以下目标进度落后:\n\n'
            for goal in behind_goals:
                message += f'🎯 {goal.name}\n'
                message += f'   当前进度: {goal.progress_percent:.1f}% ({goal.current_minutes}/{goal.target_minutes}分钟)\n'
                message += f'   剩余时间: {goal.get_remaining_minutes()}分钟\n\n'
                
            QMessageBox.warning(self, '进度警告', message)
            
    def refresh_stats(self):
        """刷新统计"""
        if len(self.goals) == 0:
            self.stats_label.setText('还没有设置任何目标')
            return
            
        # 计算统计数据
        total_goals = len(self.goals)
        completed_goals = sum(1 for g in self.goals if g.is_completed())
        behind_goals = sum(1 for g in self.goals if g.check_behind() and not g.is_completed())
        in_progress = total_goals - completed_goals - behind_goals
        
        # 计算平均进度
        avg_progress = sum(g.progress_percent for g in self.goals) / total_goals
        
        stats_html = f"""
        <div style="text-align: center;">
            <h2 style="color: #2c3e50; margin-bottom: 30px;">📊 目标完成统计</h2>
            
            <table style="width: 100%; max-width: 500px; margin: 0 auto; border-collapse: collapse;">
                <tr>
                    <td style="padding: 20px; border: 2px solid #ecf0f1; background-color: #3498db10;">
                        <div style="font-size: 36px; font-weight: bold; color: #3498db;">{total_goals}</div>
                        <div style="font-size: 14px; color: #7f8c8d;">总目标数</div>
                    </td>
                    <td style="padding: 20px; border: 2px solid #ecf0f1; background-color: #27ae6010;">
                        <div style="font-size: 36px; font-weight: bold; color: #27ae60;">{completed_goals}</div>
                        <div style="font-size: 14px; color: #7f8c8d;">已完成</div>
                    </td>
                </tr>
                <tr>
                    <td style="padding: 20px; border: 2px solid #ecf0f1; background-color: #f39c1210;">
                        <div style="font-size: 36px; font-weight: bold; color: #f39c12;">{in_progress}</div>
                        <div style="font-size: 14px; color: #7f8c8d;">进行中</div>
                    </td>
                    <td style="padding: 20px; border: 2px solid #ecf0f1; background-color: #e74c3c10;">
                        <div style="font-size: 36px; font-weight: bold; color: #e74c3c;">{behind_goals}</div>
                        <div style="font-size: 14px; color: #7f8c8d;">进度落后</div>
                    </td>
                </tr>
            </table>
            
            <div style="margin-top: 30px; padding: 20px; background-color: #9b59b610; border-radius: 8px;">
                <div style="font-size: 24px; font-weight: bold; color: #9b59b6;">{avg_progress:.1f}%</div>
                <div style="font-size: 14px; color: #7f8c8d;">平均完成率</div>
            </div>
            
            <div style="margin-top: 20px; color: #7f8c8d; font-size: 12px;">
                💡 提示：点击"目标管理"标签页可以添加或编辑目标
            </div>
        </div>
        """
        
        self.stats_label.setText(stats_html)
        self.stats_label.setStyleSheet("""
            QLabel {
                background-color: white;
                padding: 20px;
                border-radius: 4px;
                border: 1px solid #ddd;
            }
        """)
        
    def on_goal_progress_updated(self, goal):
        """目标进度更新回调"""
        self.refresh_goal_list()
        self.refresh_progress()


class AddGoalDialog(QDialog):
    """添加目标对话框"""
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setWindowTitle('➕ 添加新目标')
        self.setMinimumSize(450, 400)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
        
        self.setup_ui()
        
    def setup_ui(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        # 目标名称
        name_label = QLabel('目标名称:')
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText('例如：每日学习目标')
        self.name_edit.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        form_layout.addRow(name_label, self.name_edit)
        
        # 类别
        category_label = QLabel('类别:')
        self.category_combo = QComboBox()
        self.category_combo.addItems(['工作', '学习', '运动', '娱乐', '睡觉', '杂'])
        self.category_combo.setStyleSheet("""
            QComboBox {
                padding: 10px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        """)
        form_layout.addRow(category_label, self.category_combo)
        
        # 目标时间
        target_label = QLabel('目标时间(分钟):')
        self.target_spin = QSpinBox()
        self.target_spin.setRange(1, 14400)
        self.target_spin.setValue(120)
        self.target_spin.setSingleStep(30)
        self.target_spin.setStyleSheet("""
            QSpinBox {
                padding: 10px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        """)
        form_layout.addRow(target_label, self.target_spin)
        
        # 周期类型
        period_label = QLabel('周期类型:')
        self.period_combo = QComboBox()
        self.period_combo.addItems(['daily', 'weekly', 'monthly'])
        self.period_combo.setItemText(0, '每日')
        self.period_combo.setItemText(1, '每周')
        self.period_combo.setItemText(2, '每月')
        self.period_combo.setStyleSheet("""
            QComboBox {
                padding: 10px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        """)
        form_layout.addRow(period_label, self.period_combo)
        
        # 提示
        hint_label = QLabel('💡 提示：目标时间建议参考历史数据设置')
        hint_label.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 12px;
                font-style: italic;
            }
        """)
        form_layout.addRow(hint_label)
        
        layout.addLayout(form_layout)
        
        # 按钮
        btn_layout = QHBoxLayout()
        
        cancel_btn = QPushButton('取消')
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                padding: 12px 30px;
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        btn_layout.addStretch()
        
        save_btn = QPushButton('添加目标')
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 12px 30px;
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        save_btn.clicked.connect(self.accept)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
