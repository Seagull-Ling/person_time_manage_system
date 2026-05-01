#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time : 2024/01/01
# @Author : 
# @File : time_record_dialog.py
# @Software: PyCharm

import sys
import os
from datetime import datetime, timedelta
import hashlib
import random
import string

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QComboBox, QTimeEdit,
                             QTextEdit, QDateEdit, QFormLayout, QGroupBox,
                             QMessageBox, QSpinBox)
from PyQt5.QtCore import Qt, QTime, QDate
from PyQt5.QtGui import QFont

# 添加工具路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import SqlTools, DateTools
import pandas as pd


class TimeRecordDialog(QDialog):
    def __init__(self, user_info, parent=None):
        super().__init__(parent)
        self.user_info = user_info
        
        self.setWindowTitle('📝 记录时间')
        self.setMinimumSize(500, 450)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
        
        self.setup_ui()
        
    def setup_ui(self):
        """设置UI界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # 标题
        title_label = QLabel('添加新的时间记录')
        title_label.setStyleSheet("""
            QLabel {
                font-size: 20px;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 表单区域
        form_group = QGroupBox('记录详情')
        form_group.setStyleSheet("""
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
        
        form_layout = QFormLayout(form_group)
        form_layout.setSpacing(15)
        
        # 日期
        date_label = QLabel('日期:')
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat('yyyy-MM-dd')
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setStyleSheet("""
            QDateEdit {
                padding: 10px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QDateEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        form_layout.addRow(date_label, self.date_edit)
        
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
            QComboBox:focus {
                border: 2px solid #3498db;
            }
            QComboBox::drop-down {
                border: none;
            }
        """)
        form_layout.addRow(category_label, self.category_combo)
        
        # 开始时间
        start_label = QLabel('开始时间:')
        self.start_time = QTimeEdit()
        self.start_time.setDisplayFormat('HH:mm')
        self.start_time.setTime(QTime.currentTime().addSecs(-3600))
        self.start_time.setStyleSheet("""
            QTimeEdit {
                padding: 10px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QTimeEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        form_layout.addRow(start_label, self.start_time)
        
        # 结束时间
        end_label = QLabel('结束时间:')
        self.end_time = QTimeEdit()
        self.end_time.setDisplayFormat('HH:mm')
        self.end_time.setTime(QTime.currentTime())
        self.end_time.setStyleSheet("""
            QTimeEdit {
                padding: 10px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QTimeEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        form_layout.addRow(end_label, self.end_time)
        
        # 时长（自动计算）
        duration_label = QLabel('预计时长(分钟):')
        self.duration_spin = QSpinBox()
        self.duration_spin.setRange(1, 1440)
        self.duration_spin.setValue(60)
        self.duration_spin.setStyleSheet("""
            QSpinBox {
                padding: 10px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QSpinBox:focus {
                border: 2px solid #3498db;
            }
        """)
        form_layout.addRow(duration_label, self.duration_spin)
        
        # 描述
        desc_label = QLabel('描述:')
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText('请输入描述信息...')
        self.desc_edit.setMaximumHeight(100)
        self.desc_edit.setStyleSheet("""
            QTextEdit {
                padding: 10px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QTextEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        form_layout.addRow(desc_label, self.desc_edit)
        
        layout.addWidget(form_group)
        
        # 快速提示
        hint_label = QLabel('💡 提示: 时间记录会用于统计分析，请尽量填写完整')
        hint_label.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 12px;
                font-style: italic;
            }
        """)
        hint_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(hint_label)
        
        # 按钮区域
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
        
        save_btn = QPushButton('保存记录')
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
        save_btn.clicked.connect(self.save_record)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
        
        # 连接信号
        self.start_time.timeChanged.connect(self.auto_calculate_duration)
        self.end_time.timeChanged.connect(self.auto_calculate_duration)
        self.duration_spin.valueChanged.connect(self.auto_calculate_end_time)
        
    def auto_calculate_duration(self):
        """根据开始和结束时间自动计算时长"""
        start = self.start_time.time()
        end = self.end_time.time()
        
        # 计算分钟差
        start_minutes = start.hour() * 60 + start.minute()
        end_minutes = end.hour() * 60 + end.minute()
        
        # 处理跨天情况
        if end_minutes < start_minutes:
            end_minutes += 1440  # 24 * 60
            
        duration = end_minutes - start_minutes
        if duration > 0:
            self.duration_spin.blockSignals(True)
            self.duration_spin.setValue(duration)
            self.duration_spin.blockSignals(False)
            
    def auto_calculate_end_time(self, minutes):
        """根据时长自动计算结束时间"""
        start = self.start_time.time()
        end = start.addSecs(minutes * 60)
        self.end_time.blockSignals(True)
        self.end_time.setTime(end)
        self.end_time.blockSignals(False)
        
    def save_record(self):
        """保存记录"""
        try:
            # 获取数据
            date_str = self.date_edit.date().toString('yyyy-MM-dd')
            category = self.category_combo.currentText()
            start_time = self.start_time.time().toString('HH:mm:ss')
            end_time = self.end_time.time().toString('HH:mm:ss')
            duration = self.duration_spin.value()
            description = self.desc_edit.toPlainText().strip()
            
            # 验证
            if not description:
                QMessageBox.warning(self, '提示', '请输入描述信息！')
                self.desc_edit.setFocus()
                return
            
            # 准备数据
            data = {
                'user_id': self.user_info.id,
                'category': category,
                'description': description,
                'date_str': date_str,
                'week_nums': self.date_edit.date().dayOfWeek(),
                'start_time': start_time,
                'end_time': end_time,
                'during': duration,
                'second_category': '',
                'md5': '',
            }
            
            # 生成only_key和md5
            data['only_key'] = f"{data['user_id']}{data['date_str']}{data['start_time']}{data['end_time']}"
            
            # 生成随机md5
            md5 = hashlib.md5()
            md5.update(''.join(random.sample(string.ascii_letters + string.digits, 32)).encode('utf8'))
            data['md5'] = md5.hexdigest()
            
            # 创建DataFrame
            df = pd.DataFrame([data])
            
            # 保存到数据库
            is_update, update_date_list = SqlTools.update_time_details_df(
                self.user_info.id,
                date_str,
                date_str,
                df
            )
            
            if is_update or len(update_date_list) > 0:
                QMessageBox.information(self, '成功', '时间记录已保存！')
                self.accept()
            else:
                QMessageBox.warning(self, '提示', '记录可能已存在，请检查！')
                
        except Exception as e:
            QMessageBox.critical(self, '错误', f'保存失败: {str(e)}')
            print(f"Error saving record: {e}")
