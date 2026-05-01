#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time : 2024/01/01
# @Author : 
# @File : main_gui.py
# @Software: PyCharm

import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QMessageBox, 
                             QStackedWidget, QStatusBar, QToolBar, QAction,
                             QMenu, QMenuBar, QStyle, QSplitter, QFrame)
from PyQt5.QtCore import Qt, QTimer, QSize
from PyQt5.QtGui import QIcon, QFont

# 添加工具路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.login_window import LoginWindow
from gui.main_window import MainWindow
from gui.reminder_system import ReminderSystem
from tools import BussinessLogic


class TimeManagementApp(QApplication):
    def __init__(self, sys_argv):
        super().__init__(sys_argv)
        
        # 设置应用样式
        self.setStyle('Fusion')
        self.setApplicationName('个人时间管理系统')
        self.setApplicationVersion('1.0.0')
        
        # 启动业务逻辑后台线程
        BussinessLogic.start()
        
        # 初始化提醒系统
        self.reminder_system = ReminderSystem()
        
        # 创建主窗口
        self.login_window = None
        self.main_window = None
        
        # 显示登录窗口
        self.show_login()
        
    def show_login(self):
        """显示登录窗口"""
        self.login_window = LoginWindow()
        self.login_window.login_success.connect(self.on_login_success)
        self.login_window.show()
        
    def on_login_success(self, user_info):
        """登录成功回调"""
        # 关闭登录窗口
        if self.login_window:
            self.login_window.close()
            
        # 创建主窗口
        self.main_window = MainWindow(user_info, self.reminder_system)
        self.main_window.show()
        
    def quit(self):
        """退出应用"""
        # 停止提醒系统
        if hasattr(self, 'reminder_system'):
            self.reminder_system.stop()
            
        super().quit()


if __name__ == "__main__":
    app = TimeManagementApp(sys.argv)
    sys.exit(app.exec_())
