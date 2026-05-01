#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import SqlTools, DateTools
from tools.Entity import Time_Details, Everyday_Cache
import pandas as pd

print("=" * 60)
print("数据库数据检查")
print("=" * 60)

user_id = 1

print("\n1. 检查 Time_Details 表中的数据范围:")
conn = SqlTools.sqlite3.connect(SqlTools.g_sqlite3_path)
sql = f"SELECT MIN(date_str) as min_date, MAX(date_str) as max_date, COUNT(*) as total FROM {Time_Details.get_table_name()} WHERE user_id = {user_id}"
df = pd.read_sql_query(sql, conn)
print(df)

print("\n2. 检查 Everyday_Cache 表中的数据范围:")
sql = f"SELECT MIN(date_str) as min_date, MAX(date_str) as max_date, COUNT(*) as total FROM {Everyday_Cache.get_table_name()} WHERE user_id = {user_id}"
df = pd.read_sql_query(sql, conn)
print(df)

print("\n3. 检查 2026 年 5 月的数据:")
sql = f"SELECT * FROM {Everyday_Cache.get_table_name()} WHERE user_id = {user_id} AND date_str >= '2026-05-01' AND date_str <= '2026-05-31'"
df = pd.read_sql_query(sql, conn)
print(f"记录数: {len(df)}")
if len(df) > 0:
    print(df[['date_str', 'category', 'during', 'nums', 'word_cloud']].head(10))

print("\n4. 检查 2026 年 4 月的数据:")
sql = f"SELECT * FROM {Everyday_Cache.get_table_name()} WHERE user_id = {user_id} AND date_str >= '2026-04-01' AND date_str <= '2026-04-30'"
df = pd.read_sql_query(sql, conn)
print(f"记录数: {len(df)}")
if len(df) > 0:
    print(df[['date_str', 'category', 'during', 'nums', 'word_cloud']].head(10))

print("\n5. 检查 2026 年第 18 周的数据 (2026-04-26 到 2026-05-02):")
sql = f"SELECT * FROM {Everyday_Cache.get_table_name()} WHERE user_id = {user_id} AND date_str >= '2026-04-26' AND date_str <= '2026-05-02'"
df = pd.read_sql_query(sql, conn)
print(f"记录数: {len(df)}")
if len(df) > 0:
    print(df[['date_str', 'category', 'during', 'nums', 'word_cloud']])

conn.close()

print("\n" + "=" * 60)
print("测试 WeeklyCacheCalcService:")
print("=" * 60)

from tools.CacheCalcTools import WeeklyCacheCalcService

monday = "2026-04-26"
sunday = "2026-05-02"

week_service = WeeklyCacheCalcService(user_id, monday, sunday)
result = week_service.get_cache_result()
print(f"结果类型: {type(result)}")
print(f"结果键: {result.keys() if result else '空字典'}")
if result:
    print(f"start_date: {result.get('start_date')}")
    print(f"end_date: {result.get('end_date')}")
    print(f"working_tomato_nums: {result.get('working_tomato_nums')}")
    print(f"study_tomato_nums: {result.get('study_tomato_nums')}")
    print(f"each_category_time_sum: {result.get('each_category_time_sum')}")

print("\n" + "=" * 60)
print("测试 MonthlyCacheCalcSerive:")
print("=" * 60)

from tools.CacheCalcTools import MonthlyCacheCalcSerive

month_str = "2026-04"
month_service = MonthlyCacheCalcSerive(user_id, month_str)
result = month_service.get_cache_result()
print(f"2026-04 结果类型: {type(result)}")
print(f"2026-04 结果键: {result.keys() if result else '空字典'}")
if result:
    print(f"start_date: {result.get('start_date')}")
    print(f"end_date: {result.get('end_date')}")
    print(f"working_tomato_nums: {result.get('working_tomato_nums')}")
    print(f"study_tomato_nums: {result.get('study_tomato_nums')}")
    print(f"word_cloud 数量: {len(result.get('word_cloud', []))}")

month_str = "2026-05"
month_service = MonthlyCacheCalcSerive(user_id, month_str)
result = month_service.get_cache_result()
print(f"\n2026-05 结果类型: {type(result)}")
print(f"2026-05 结果键: {result.keys() if result else '空字典'}")

print("\n" + "=" * 60)
print("测试 YearlyCacheCalcService:")
print("=" * 60)

from tools.CacheCalcTools import YearlyCacheCalcService

year_str = "2026"
year_service = YearlyCacheCalcService(user_id, year_str)
result = year_service.get_cache_result()
print(f"结果类型: {type(result)}")
print(f"结果键: {result.keys() if result else '空字典'}")
if result:
    print(f"year: {result.get('year')}")
    print(f"working_tomato_nums: {result.get('working_tomato_nums')}")
    print(f"study_tomato_nums: {result.get('study_tomato_nums')}")
    print(f"word_cloud 数量: {len(result.get('word_cloud', []))}")
