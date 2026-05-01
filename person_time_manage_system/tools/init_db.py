#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import SqlTools
from tools.Entity import User_Info, Time_Details, Everyday_Cache
from tools.SqlTools import set_db_name, get_cursor, execute_sql

def init_database():
    """初始化数据库"""
    print("初始化数据库...")
    
    User_Info.try_create_table()
    Time_Details.try_create_table()
    Everyday_Cache.try_create_table()
    
    print("数据库表创建完成！")

def create_admin_user():
    """创建admin用户"""
    print("\n创建admin用户...")
    
    try:
        admin = User_Info.get(user_name="admin")
        print("admin用户已存在，密码是 'admin'")
        return admin
    except:
        pass
    
    admin = User_Info()
    admin.user_name = "admin"
    admin.password = "admin"
    admin.active = 1
    admin.auth_token_file = ""
    admin.calender_server = ""
    admin.calender_name = ""
    admin.email = ""
    admin.auth_code = ""
    admin.save()
    
    print("admin用户创建成功！")
    print("用户名: admin")
    print("密码: admin")
    
    return admin

if __name__ == "__main__":
    print("=" * 50)
    print("个人时间管理系统 - 数据库初始化")
    print("=" * 50)
    
    init_database()
    admin = create_admin_user()
    
    print("\n" + "=" * 50)
    print("初始化完成！")
    print("=" * 50)
    print(f"用户ID: {admin.id}")
    print("用户名: admin")
    print("密码: admin")
    print("\n接下来运行 generate_test_data.py 生成测试数据")
