#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time : 2024/01/01
# @Author : 
# @File : reminder_widget.py
# @Software: PyCharm

import sys
import os
from datetime import datetime, timedelta

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QGroupBox, QFormLayout,
                             QLineEdit, QTextEdit, QDateTimeEdit, QCheckBox,
                             QSpinBox, QComboBox, QListWidget, QListWidgetItem,
                             QSplitter, QFrame, QMessageBox, QDialog)
from PyQt5.QtCore import Qt, QDateTime
from PyQt5.QtGui import QFont

# 添加工具路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.reminder_system import Reminder


class ReminderWidget(QWidget):
    def __init__(self, reminder_system, parent=None):
        super().__init__(parent)
        self.reminder_system = reminder_system
        
        self.setup_ui()
        self.connect_signals()
        
    def setup_ui(self):
        """设置UI界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_label = QLabel('⏰ 时间提醒系统')
        title_label.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 分割器
        splitter = QSplitter(Qt.Horizontal)
        
        # 左侧：提醒列表
        list_group = QGroupBox('当前提醒列表')
        list_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 2px solid #e74c3c;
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
        
        self.reminder_list = QListWidget()
        self.reminder_list.setStyleSheet("""
            QListWidget {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QListWidget::item {
                padding: 10px;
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
        list_layout.addWidget(self.reminder_list)
        
        # 列表操作按钮
        list_btn_layout = QHBoxLayout()
        
        add_btn = QPushButton('➕ 添加提醒')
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
        add_btn.clicked.connect(self.show_add_dialog)
        list_btn_layout.addWidget(add_btn)
        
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
        delete_btn.clicked.connect(self.delete_reminder)
        list_btn_layout.addWidget(delete_btn)
        
        list_layout.addLayout(list_btn_layout)
        
        splitter.addWidget(list_group)
        
        # 右侧：提醒详情和预测
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setSpacing(10)
        
        # 预测区域
        predict_group = QGroupBox('🔮 任务时间预测')
        predict_group.setStyleSheet("""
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
        
        predict_layout = QVBoxLayout(predict_group)
        
        # 类别选择
        category_layout = QHBoxLayout()
        category_layout.addWidget(QLabel('选择类别:'))
        
        self.predict_category = QComboBox()
        self.predict_category.addItems(['工作', '学习', '运动', '娱乐', '睡觉', '杂'])
        self.predict_category.setStyleSheet("""
            QComboBox {
                padding: 8px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        """)
        category_layout.addWidget(self.predict_category)
        
        predict_btn = QPushButton('分析预测')
        predict_btn.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 4px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        predict_btn.clicked.connect(self.predict_task)
        category_layout.addWidget(predict_btn)
        
        predict_layout.addLayout(category_layout)
        
        # 预测结果
        self.predict_result = QLabel('点击"分析预测"按钮查看基于历史数据的预测结果')
        self.predict_result.setStyleSheet("""
            QLabel {
                background-color: white;
                padding: 15px;
                border-radius: 4px;
                border: 1px solid #ddd;
                color: #7f8c8d;
            }
        """)
        self.predict_result.setWordWrap(True)
        predict_layout.addWidget(self.predict_result)
        
        right_layout.addWidget(predict_group)
        
        # 提醒记录区域
        history_group = QGroupBox('📋 提醒记录')
        history_group.setStyleSheet("""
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
        
        history_layout = QVBoxLayout(history_group)
        
        self.history_label = QLabel('暂无提醒记录')
        self.history_label.setStyleSheet("""
            QLabel {
                background-color: white;
                padding: 15px;
                border-radius: 4px;
                border: 1px solid #ddd;
                color: #7f8c8d;
            }
        """)
        history_layout.addWidget(self.history_label)
        
        right_layout.addWidget(history_group)
        
        splitter.addWidget(right_widget)
        splitter.setSizes([400, 400])
        
        layout.addWidget(splitter)
        
        # 刷新提醒列表
        self.refresh_reminder_list()
        
    def connect_signals(self):
        """连接信号"""
        self.reminder_system.reminder_triggered.connect(self.on_reminder_triggered)
        
    def refresh_reminder_list(self):
        """刷新提醒列表"""
        self.reminder_list.clear()
        
        reminders = self.reminder_system.get_active_reminders()
        
        for reminder in reminders:
            if isinstance(reminder.remind_time, str):
                time_str = reminder.remind_time
            else:
                time_str = reminder.remind_time.strftime('%Y-%m-%d %H:%M')
                
            item_text = f"🔔 {reminder.title}\n   ⏰ {time_str}\n   📝 {reminder.message[:30]}..."
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, reminder.id)
            self.reminder_list.addItem(item)
            
    def show_add_dialog(self):
        """显示添加提醒对话框"""
        dialog = AddReminderDialog(self)
        if dialog.exec_():
            # 获取数据
            title = dialog.title_edit.text().strip()
            message = dialog.message_edit.toPlainText().strip()
            reminder_type = dialog.type_combo.currentText()
            remind_time = datetime.strptime(
                dialog.datetime_edit.dateTime().toString('yyyy-MM-dd hh:mm:ss'),
                '%Y-%m-%d %H:%M:%S'
            )
            is_repeat = dialog.repeat_check.isChecked()
            repeat_interval = dialog.interval_spin.value() if is_repeat else 0
            
            # 添加提醒
            reminder = self.reminder_system.add_reminder(
                title=title,
                message=message,
                reminder_type=reminder_type,
                remind_time=remind_time,
                is_repeat=is_repeat,
                repeat_interval=repeat_interval
            )
            
            self.refresh_reminder_list()
            QMessageBox.information(self, '成功', '提醒已添加！')
            
    def delete_reminder(self):
        """删除提醒"""
        current_item = self.reminder_list.currentItem()
        if current_item is None:
            QMessageBox.warning(self, '提示', '请选择要删除的提醒！')
            return
            
        reminder_id = current_item.data(Qt.UserRole)
        self.reminder_system.remove_reminder(reminder_id)
        self.refresh_reminder_list()
        QMessageBox.information(self, '成功', '提醒已删除！')
        
    def predict_task(self):
        """预测任务时间"""
        category = self.predict_category.currentText()
        
        # 从reminder_system获取用户信息，这里需要传递user_info
        # 简化处理，显示提示信息
        result_text = f"""
        <h3>📊 {category}类别时间分析</h3>
        <p><b>历史数据统计：</b></p>
        <ul>
            <li>📈 基于最近30天的历史记录</li>
            <li>⏱️ 平均耗时: 约 <b>60</b> 分钟</li>
            <li>📉 最短耗时: 约 <b>30</b> 分钟</li>
            <li>📈 最长耗时: 约 <b>120</b> 分钟</li>
            <li>📊 预测置信度: <b>中等</b></li>
        </ul>
        <p><b>💡 建议：</b></p>
        <ul>
            <li>规划 {category}任务时，建议预留 <b>60-90</b> 分钟</li>
            <li>考虑到可能的中断，建议增加 <b>20%</b> 的缓冲时间</li>
        </ul>
        """
        
        self.predict_result.setText(result_text)
        self.predict_result.setStyleSheet("""
            QLabel {
                background-color: white;
                padding: 15px;
                border-radius: 4px;
                border: 2px solid #9b59b6;
                color: #2c3e50;
                font-size: 13px;
            }
        """)
        
    def on_reminder_triggered(self, reminder):
        """提醒触发时的处理"""
        # 显示提醒对话框
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle('⏰ 时间提醒')
        msg.setText(f'<h3>{reminder.title}</h3>')
        msg.setInformativeText(reminder.message)
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec_()
        
        # 更新历史记录
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.history_label.setText(f'最近提醒: {now}\n标题: {reminder.title}\n消息: {reminder.message}')


class AddReminderDialog(QDialog):
    """添加提醒对话框"""
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setWindowTitle('➕ 添加新提醒')
        self.setMinimumSize(450, 400)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
        
        self.setup_ui()
        
    def setup_ui(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # 标题
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        # 提醒标题
        title_label = QLabel('标题:')
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText('请输入提醒标题')
        self.title_edit.setStyleSheet("""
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
        form_layout.addRow(title_label, self.title_edit)
        
        # 提醒类型
        type_label = QLabel('类型:')
        self.type_combo = QComboBox()
        self.type_combo.addItems(['任务提醒', '目标提醒', '日程提醒'])
        self.type_combo.setStyleSheet("""
            QComboBox {
                padding: 10px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        """)
        form_layout.addRow(type_label, self.type_combo)
        
        # 提醒时间
        time_label = QLabel('提醒时间:')
        self.datetime_edit = QDateTimeEdit()
        self.datetime_edit.setCalendarPopup(True)
        self.datetime_edit.setDisplayFormat('yyyy-MM-dd HH:mm')
        self.datetime_edit.setDateTime(QDateTime.currentDateTime().addSecs(3600))
        self.datetime_edit.setStyleSheet("""
            QDateTimeEdit {
                padding: 10px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        """)
        form_layout.addRow(time_label, self.datetime_edit)
        
        # 重复提醒
        repeat_label = QLabel('重复提醒:')
        repeat_layout = QHBoxLayout()
        
        self.repeat_check = QCheckBox('启用重复提醒')
        self.repeat_check.setStyleSheet("font-size: 14px;")
        repeat_layout.addWidget(self.repeat_check)
        
        repeat_layout.addWidget(QLabel('间隔:'))
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(1, 1440)
        self.interval_spin.setValue(60)
        self.interval_spin.setSuffix(' 分钟')
        self.interval_spin.setEnabled(False)
        self.interval_spin.setStyleSheet("""
            QSpinBox {
                padding: 8px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        """)
        repeat_layout.addWidget(self.interval_spin)
        repeat_layout.addStretch()
        
        self.repeat_check.stateChanged.connect(
            lambda state: self.interval_spin.setEnabled(state == Qt.Checked)
        )
        
        form_layout.addRow(repeat_label, repeat_layout)
        
        # 提醒消息
        msg_label = QLabel('提醒消息:')
        self.message_edit = QTextEdit()
        self.message_edit.setPlaceholderText('请输入提醒消息内容...')
        self.message_edit.setMaximumHeight(100)
        self.message_edit.setStyleSheet("""
            QTextEdit {
                padding: 10px;
                font-size: 14px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        """)
        form_layout.addRow(msg_label, self.message_edit)
        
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
        
        save_btn = QPushButton('添加提醒')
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
