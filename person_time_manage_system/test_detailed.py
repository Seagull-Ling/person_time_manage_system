#!/usr/bin/env python
# -*- coding: utf-8 -*-
# 详细测试脚本，找出datetime问题

import sys
import os

# 设置路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("详细测试：找出 datetime 问题")
print("=" * 60)

# 测试1：检查导入
print("\n1. 测试 datetime 导入...")
try:
    from datetime import datetime, timedelta
    print("   ✓ from datetime import datetime, timedelta 成功")
    print(f"   - datetime 类型: {type(datetime)}")
    print(f"   - timedelta 类型: {type(timedelta)}")
    
    # 测试使用
    d = datetime.now()
    print(f"   - datetime.now() = {d}")
    
    delta = timedelta(days=1)
    print(f"   - timedelta(days=1) = {delta}")
    
    d2 = d + delta
    print(f"   - datetime + timedelta = {d2}")
    
except Exception as e:
    print(f"   ✗ 错误: {e}")
    import traceback
    traceback.print_exc()

# 测试2：检查 SqlTools
print("\n2. 测试 SqlTools 导入...")
try:
    from tools import SqlTools
    print("   ✓ SqlTools 导入成功")
    
    # 检查 SqlTools 中的 datetime 使用
    print(f"   - SqlTools 使用的导入方式: import datetime")
    
except Exception as e:
    print(f"   ✗ 错误: {e}")
    import traceback
    traceback.print_exc()

# 测试3：检查 DateTools
print("\n3. 测试 DateTools 导入...")
try:
    from tools import DateTools
    print("   ✓ DateTools 导入成功")
    
    # 测试 DateTools 的函数
    print("   - 测试 calc_month_begin_end_date...")
    month_start, month_end = DateTools.calc_month_begin_end_date('2026-05')
    print(f"   - 2026-05 的开始日期: {month_start}")
    print(f"   - 2026-05 的结束日期: {month_end}")
    
except Exception as e:
    print(f"   ✗ 错误: {e}")
    import traceback
    traceback.print_exc()

# 测试4：模拟 monthly_view 中的代码
print("\n4. 模拟 monthly_view 中的 load_data 代码...")
try:
    # 模拟导入
    from datetime import datetime, timedelta
    from tools import SqlTools, DateTools
    import pandas as pd
    
    print("   ✓ 所有模块导入成功")
    
    # 模拟 monthly_view 中的代码
    print("   - 测试日期计算...")
    current_date = datetime.now()
    print(f"   - 当前日期: {current_date}")
    
    month_start, month_end = DateTools.calc_month_begin_end_date(
        current_date.strftime('%Y-%m')
    )
    print(f"   - 本月开始: {month_start}")
    print(f"   - 本月结束: {month_end}")
    
    # 测试 timedelta 使用
    print("   - 测试 timedelta 使用...")
    start = datetime.strptime(month_start, '%Y-%m-%d')
    end = datetime.strptime(month_end, '%Y-%m-%d')
    print(f"   - start = {start}")
    print(f"   - end = {end}")
    
    # 测试循环中的 timedelta
    print("   - 测试循环中的 timedelta...")
    current = start
    count = 0
    while current <= end and count < 5:  # 只测试前5天
        date_str = current.strftime('%Y-%m-%d')
        print(f"   - {date_str}")
        current += timedelta(days=1)  # 这里是关键！
        count += 1
    
    print("   ✓ 所有测试通过！")
    
except AttributeError as e:
    print(f"   ✗ AttributeError: {e}")
    print("\n   错误分析：")
    print("   - 'datetime.datetime' has no attribute 'timedelta' 这个错误通常表示：")
    print("   - 代码中使用了 'from datetime import datetime'")
    print("   - 然后尝试使用 'datetime.timedelta(...)'")
    print("   - 但 'datetime' 现在是一个类，不是模块")
    print("\n   修复方法：")
    print("   - 将 'from datetime import datetime' 改为 'from datetime import datetime, timedelta'")
    print("   - 将 'datetime.timedelta(days=1)' 改为 'timedelta(days=1)'")
    import traceback
    traceback.print_exc()
    
except Exception as e:
    print(f"   ✗ 其他错误: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
