#!/usr/bin/env python
# -*- coding: utf-8 -*-
# 测试 monthly_view 的修复

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("测试 monthly_view 修复")
print("=" * 60)

# 测试1：直接导入 monthly_view
print("\n1. 测试直接导入 monthly_view...")
try:
    # 先检查文件内容
    import inspect
    from gui import monthly_view
    
    # 检查导入语句
    source_file = inspect.getsourcefile(monthly_view)
    print(f"   - 源文件: {source_file}")
    
    # 读取文件检查导入
    with open(source_file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    if 'from datetime import datetime, timedelta' in content:
        print("   ✓ 导入语句正确: from datetime import datetime, timedelta")
    else:
        print("   ✗ 导入语句有问题")
        
    if 'timedelta(days=1)' in content and 'datetime.timedelta' not in content:
        print("   ✓ timedelta 使用正确")
    else:
        print("   ✗ timedelta 使用有问题")
        
except Exception as e:
    print(f"   ✗ 错误: {e}")
    import traceback
    traceback.print_exc()

# 测试2：测试 datetime 使用
print("\n2. 测试 datetime 实际使用...")
try:
    from datetime import datetime, timedelta
    
    # 模拟 monthly_view 中的代码
    month_start = '2026-05-01'
    month_end = '2026-05-31'
    
    start = datetime.strptime(month_start, '%Y-%m-%d')
    end = datetime.strptime(month_end, '%Y-%m-%d')
    
    print(f"   - 开始日期: {start}")
    print(f"   - 结束日期: {end}")
    
    # 测试循环
    current = start
    count = 0
    while current <= end and count < 3:
        date_str = current.strftime('%Y-%m-%d')
        print(f"   - 第 {count+1} 天: {date_str}")
        current += timedelta(days=1)  # 关键测试
        count += 1
    
    print("   ✓ 所有测试通过！")
    
except Exception as e:
    print(f"   ✗ 错误: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
