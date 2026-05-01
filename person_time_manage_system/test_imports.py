#!/usr/bin/env python
# -*- coding: utf-8 -*-
# 测试脚本，检查datetime导入问题

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing datetime imports...")
print("="*50)

# 测试 monthly_view
try:
    from gui.monthly_view import MonthlyView
    print("✓ MonthlyView imported successfully")
except Exception as e:
    print(f"✗ MonthlyView import error: {e}")
    import traceback
    traceback.print_exc()

print("-"*50)

# 测试 weekly_view
try:
    from gui.weekly_view import WeeklyView
    print("✓ WeeklyView imported successfully")
except Exception as e:
    print(f"✗ WeeklyView import error: {e}")
    import traceback
    traceback.print_exc()

print("-"*50)

# 测试 yearly_view
try:
    from gui.yearly_view import YearlyView
    print("✓ YearlyView imported successfully")
except Exception as e:
    print(f"✗ YearlyView import error: {e}")
    import traceback
    traceback.print_exc()

print("-"*50)

# 测试具体的 datetime 使用
print("\nTesting datetime usage in modules...")
print("="*50)

# 检查导入方式
import inspect

print("\nChecking monthly_view imports:")
try:
    import gui.monthly_view as mv
    source = inspect.getsourcefile(mv)
    print(f"Source file: {source}")
    
    # 检查文件内容
    with open(source, 'r', encoding='utf-8') as f:
        content = f.read()
        if 'from datetime import datetime, timedelta' in content:
            print("✓ Correct import: from datetime import datetime, timedelta")
        else:
            print("✗ Import issue found")
            
        # 检查 timedelta 使用
        if 'datetime.timedelta' in content:
            print("✗ Found datetime.timedelta usage (should be just timedelta)")
        else:
            print("✓ No datetime.timedelta usage")
            
except Exception as e:
    print(f"Error: {e}")

print("\n" + "="*50)
print("Test completed!")
