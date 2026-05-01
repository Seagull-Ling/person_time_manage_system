#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time : 2024/01/01
# @Author : 
# @File : main_window.py
# @Software: PyCharm

import sys
import os
from datetime import datetime

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QMessageBox, QStackedWidget,
                             QStatusBar, QToolBar, QAction, QMenu, QMenuBar,
                             QSplitter, QListWidget, QListWidgetItem, QFrame,
                             QTabWidget)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QIcon, QFont, QColor, QPalette

# 添加工具路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.weekly_view import WeeklyView
from gui.monthly_view import MonthlyView
from gui.yearly_view import YearlyView
from gui.time_record_dialog import TimeRecordDialog
from gui.planning_module import PlanningModule
from gui.reminder_widget import ReminderWidget


class MainWindow(QMainWindow):
    def __init__(self, user_info, reminder_system, parent=None):
        super().__init__(parent)
        
        self.user_info = user_info
        self.reminder_system = reminder_system
        
        self.setWindowTitle(f'个人时间管理系统 - {user_info.user_name}')
        self.setMinimumSize(1200, 800)
        
        self.setup_ui()
        self.setup_menu()
        self.setup_toolbar()
        self.setup_statusbar()
        
    def setup_ui(self):
        """设置主界面UI"""
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 左侧导航栏
        nav_frame = QFrame()
        nav_frame.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border: none;
            }
        """)
        nav_frame.setFixedWidth(200)
        
        nav_layout = QVBoxLayout(nav_frame)
        nav_layout.setSpacing(0)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        
        # 用户信息
        user_frame = QFrame()
        user_frame.setStyleSheet("""
            QFrame {
                background-color: #34495e;
                padding: 15px;
            }
        """)
        user_layout = QVBoxLayout(user_frame)
        
        username_label = QLabel(f"欢迎, {self.user_info.user_name}")
        username_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14px;
                font-weight: bold;
            }
        """)
        user_layout.addWidget(username_label)
        
        login_time_label = QLabel(f"登录时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        login_time_label.setStyleSheet("""
            QLabel {
                color: #bdc3c7;
                font-size: 11px;
            }
        """)
        user_layout.addWidget(login_time_label)
        
        nav_layout.addWidget(user_frame)
        
        # 导航列表
        self.nav_list = QListWidget()
        self.nav_list.setStyleSheet("""
            QListWidget {
                background-color: #2c3e50;
                border: none;
                color: white;
                font-size: 14px;
            }
            QListWidget::item {
                padding: 15px 20px;
                border-bottom: 1px solid #34495e;
            }
            QListWidget::item:selected {
                background-color: #3498db;
            }
            QListWidget::item:hover {
                background-color: #34495e;
            }
        """)
        
        # 添加导航项
        nav_items = [
            ('📊 每周汇总', 'weekly'),
            ('📈 每月汇总', 'monthly'),
            ('📉 每年汇总', 'yearly'),
            ('⏰ 时间提醒', 'reminder'),
            ('🎯 目标规划', 'planning'),
            ('📝 记录时间', 'record')
        ]
        
        for name, key in nav_items:
            item = QListWidgetItem(name)
            item.setData(Qt.UserRole, key)
            self.nav_list.addItem(item)
        
        self.nav_list.currentRowChanged.connect(self.on_nav_changed)
        self.nav_list.itemClicked.connect(self.on_nav_clicked)
        
        nav_layout.addWidget(self.nav_list)
        
        # 右侧内容区域
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("""
            QStackedWidget {
                background-color: #ecf0f1;
            }
        """)
        
        # 添加各个视图
        self.weekly_view = WeeklyView(self.user_info)
        self.monthly_view = MonthlyView(self.user_info)
        self.yearly_view = YearlyView(self.user_info)
        self.reminder_widget = ReminderWidget(self.reminder_system)
        self.planning_module = PlanningModule(self.user_info, self.reminder_system)
        
        self.content_stack.addWidget(self.weekly_view)
        self.content_stack.addWidget(self.monthly_view)
        self.content_stack.addWidget(self.yearly_view)
        self.content_stack.addWidget(self.reminder_widget)
        self.content_stack.addWidget(self.planning_module)
        
        # 占位widget，用于记录时间功能
        self.placeholder_widget = QLabel("点击上方工具栏的\"记录时间\"按钮来添加新的时间记录")
        self.placeholder_widget.setAlignment(Qt.AlignCenter)
        self.placeholder_widget.setStyleSheet("font-size: 18px; color: #7f8c8d;")
        self.content_stack.addWidget(self.placeholder_widget)
        
        # 分割器
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(nav_frame)
        splitter.addWidget(self.content_stack)
        splitter.setSizes([200, 1000])
        
        main_layout.addWidget(splitter)
        
        # 默认选中第一项
        self.nav_list.setCurrentRow(0)
        
    def setup_menu(self):
        """设置菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu('文件(&F)')
        
        record_action = QAction('记录时间(&R)', self)
        record_action.setShortcut('Ctrl+R')
        record_action.triggered.connect(self.open_record_dialog)
        file_menu.addAction(record_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('退出(&X)', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 视图菜单
        view_menu = menubar.addMenu('视图(&V)')
        
        weekly_action = QAction('每周汇总(&W)', self)
        weekly_action.triggered.connect(lambda: self.nav_list.setCurrentRow(0))
        view_menu.addAction(weekly_action)
        
        monthly_action = QAction('每月汇总(&M)', self)
        monthly_action.triggered.connect(lambda: self.nav_list.setCurrentRow(1))
        view_menu.addAction(monthly_action)
        
        yearly_action = QAction('每年汇总(&Y)', self)
        yearly_action.triggered.connect(lambda: self.nav_list.setCurrentRow(2))
        view_menu.addAction(yearly_action)
        
        # 工具菜单
        tools_menu = menubar.addMenu('工具(&T)')
        
        reminder_action = QAction('提醒设置(&A)', self)
        reminder_action.triggered.connect(lambda: self.nav_list.setCurrentRow(3))
        tools_menu.addAction(reminder_action)
        
        planning_action = QAction('目标规划(&P)', self)
        planning_action.triggered.connect(lambda: self.nav_list.setCurrentRow(4))
        tools_menu.addAction(planning_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu('帮助(&H)')
        
        about_action = QAction('关于(&A)', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
    def setup_toolbar(self):
        """设置工具栏"""
        toolbar = self.addToolBar('主要工具栏')
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(24, 24))
        
        # 记录时间按钮
        record_btn = QPushButton('📝 记录时间')
        record_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        record_btn.clicked.connect(self.open_record_dialog)
        toolbar.addWidget(record_btn)
        
        toolbar.addSeparator()
        
        # 刷新按钮
        refresh_btn = QPushButton('🔄 刷新数据')
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
        refresh_btn.clicked.connect(self.refresh_data)
        toolbar.addWidget(refresh_btn)
        
    def setup_statusbar(self):
        """设置状态栏"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage('就绪')
        
    def on_nav_changed(self, index):
        """导航项改变事件"""
        if 0 <= index < self.content_stack.count():
            self.content_stack.setCurrentIndex(index)
            
    def on_nav_clicked(self, item):
        """导航项点击事件"""
        key = item.data(Qt.UserRole)
        if key == 'record':
            self.open_record_dialog()
            
    def open_record_dialog(self):
        """打开记录时间对话框"""
        dialog = TimeRecordDialog(self.user_info, self)
        if dialog.exec_():
            # 刷新数据
            self.refresh_data()
            
    def refresh_data(self):
        """刷新数据"""
        current_index = self.content_stack.currentIndex()
        
        if current_index == 0:  # 每周
            self.weekly_view.refresh()
        elif current_index == 1:  # 每月
            self.monthly_view.refresh()
        elif current_index == 2:  # 每年
            self.yearly_view.refresh()
            
        self.status_bar.showMessage(f'数据已刷新 - {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
        
    def show_about(self):
        """显示关于对话框"""
        QMessageBox.about(
            self,
            '关于',
            '<h2>个人时间管理系统</h2>'
            '<p>版本: 1.0.0</p>'
            '<p>功能说明:</p>'
            '<ul>'
            '<li>📊 每周/每月/每年时间统计</li>'
            '<li>⏰ 时间提醒功能</li>'
            '<li>🎯 目标规划与进度跟踪</li>'
            '<li>📝 时间记录与分析</li>'
            '</ul>'
        )
        
    def closeEvent(self, event):
        """窗口关闭事件"""
        reply = QMessageBox.question(
            self,
            '确认退出',
            '确定要退出个人时间管理系统吗？',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()
