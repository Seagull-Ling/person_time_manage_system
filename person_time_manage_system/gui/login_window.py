#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time : 2024/01/01
# @Author : 
# @File : login_window.py
# @Software: PyCharm

import sys
import os
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, 
                             QLabel, QLineEdit, QPushButton, QMessageBox,
                             QFrame, QWidget)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QPixmap

# 添加工具路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import SqlTools


class LoginWindow(QDialog):
    login_success = pyqtSignal(object)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('个人时间管理系统 - 登录')
        self.setFixedSize(500, 400)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
        
        self.setup_ui()
        
    def setup_ui(self):
        """设置UI界面"""
        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 标题区域
        title_frame = QFrame()
        title_frame.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
            }
        """)
        title_layout = QVBoxLayout(title_frame)
        title_layout.setAlignment(Qt.AlignCenter)
        
        title_label = QLabel('个人时间管理系统')
        title_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 24px;
                font-weight: bold;
            }
        """)
        title_layout.addWidget(title_label)
        
        subtitle_label = QLabel('Personal Time Management System')
        subtitle_label.setStyleSheet("""
            QLabel {
                color: #bdc3c7;
                font-size: 12px;
            }
        """)
        title_layout.addWidget(subtitle_label)
        
        main_layout.addWidget(title_frame)
        
        # 登录表单区域
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-bottom-left-radius: 10px;
                border-bottom-right-radius: 10px;
            }
        """)
        form_layout = QVBoxLayout(form_frame)
        form_layout.setSpacing(20)
        form_layout.setContentsMargins(50, 40, 50, 40)
        
        # 用户名输入
        username_layout = QVBoxLayout()
        username_label = QLabel('用户名:')
        username_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText('请输入用户名')
        self.username_edit.setStyleSheet("""
            QLineEdit {
                padding: 12px;
                border: 1px solid #ddd;
                border-radius: 5px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        self.username_edit.setText('admin')
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.username_edit)
        form_layout.addLayout(username_layout)
        
        # 密码输入
        password_layout = QVBoxLayout()
        password_label = QLabel('密码:')
        password_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText('请输入密码')
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setStyleSheet("""
            QLineEdit {
                padding: 12px;
                border: 1px solid #ddd;
                border-radius: 5px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        self.password_edit.setText('admin')
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_edit)
        form_layout.addLayout(password_layout)
        
        # 登录按钮
        login_button = QPushButton('登 录')
        login_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 5px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #1abc9c;
            }
        """)
        login_button.clicked.connect(self.do_login)
        self.password_edit.returnPressed.connect(self.do_login)
        form_layout.addWidget(login_button)
        
        # 提示信息
        hint_label = QLabel('默认账号: admin / admin')
        hint_label.setStyleSheet("color: #95a5a6; font-size: 11px;")
        hint_label.setAlignment(Qt.AlignCenter)
        form_layout.addWidget(hint_label)
        
        main_layout.addWidget(form_frame)
        
    def do_login(self):
        """执行登录"""
        username = self.username_edit.text().strip()
        password = self.password_edit.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, '提示', '请输入用户名和密码！')
            return
        
        # 验证用户
        user_info = SqlTools.fetch_user_info(username)
        
        if user_info is not None and user_info.password == password:
            # 登录成功
            QMessageBox.information(self, '成功', '登录成功！')
            self.login_success.emit(user_info)
            self.accept()
        else:
            QMessageBox.warning(self, '错误', '用户名或密码错误！')
            self.password_edit.clear()
            self.password_edit.setFocus()
