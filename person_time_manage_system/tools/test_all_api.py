#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import SqlTools, DateTools
from tools.Entity import User_Info
from tools.CacheCalcTools import WeeklyCacheCalcService, MonthlyCacheCalcSerive, YearlyCacheCalcService
from tools.AnalysisTools import MultiDimensionAnalysis, TrendAnalysis, EfficiencyAnalysis, ReportGenerator

print("=" * 60)
print("全面API测试")
print("=" * 60)

user_id = 1

print("\n" + "=" * 60)
print("1. 测试每周概况 API")
print("=" * 60)

monday, sunday = DateTools.calc_week_begin_end_date("2026-05-01")
print(f"当前周: {monday} 到 {sunday}")

week_service = WeeklyCacheCalcService(user_id, monday, sunday)
result = week_service.get_cache_result()
print(f"结果类型: {type(result)}")
print(f"结果键: {list(result.keys()) if result else '空字典'}")
if result:
    print(f"start_date: {result.get('start_date')}")
    print(f"end_date: {result.get('end_date')}")
    print(f"working_tomato_nums: {result.get('working_tomato_nums')}")
    print(f"study_tomato_nums: {result.get('study_tomato_nums')}")
    print(f"sleep_hours: {result.get('sleep_hours', {}).keys() if result.get('sleep_hours') else '无'}")
    print(f"every_day_category_details keys: {result.get('every_day_category_details', {}).keys() if result.get('every_day_category_details') else '无'}")

print("\n" + "=" * 60)
print("2. 测试每月概况 API")
print("=" * 60)

month_str = "2026-04"
print(f"当前月: {month_str}")

# 模拟 CacheCalcService.calc_monthly_cache
from tools.DateTools import calc_last_month_begin_end_date

last_month_1, last_month_2 = calc_last_month_begin_end_date("2026-04-01")
print(f"上月: {last_month_1} 到 {last_month_2}")

this_month_service = MonthlyCacheCalcSerive(user_id, "2026-04")
last_month_service = MonthlyCacheCalcSerive(user_id, last_month_1[:7])

result_this = this_month_service.get_cache_result()
result_last = last_month_service.get_cache_result()

print(f"\n本月 (2026-04) 结果:")
print(f"结果类型: {type(result_this)}")
print(f"结果键: {list(result_this.keys()) if result_this else '空字典'}")
if result_this:
    print(f"start_date: {result_this.get('start_date')}")
    print(f"end_date: {result_this.get('end_date')}")
    print(f"working_tomato_nums: {result_this.get('working_tomato_nums')}")
    print(f"study_tomato_nums: {result_this.get('study_tomato_nums')}")
    print(f"word_cloud 数量: {len(result_this.get('word_cloud', []))}")
    print(f"ability_redar: {result_this.get('ability_redar')}")
    print(f"living_time keys: {result_this.get('living_time', {}).keys() if result_this.get('living_time') else '无'}")

print(f"\n上月 ({last_month_1[:7]}) 结果:")
print(f"结果类型: {type(result_last)}")
print(f"结果键: {list(result_last.keys()) if result_last else '空字典'}")
if result_last:
    print(f"start_date: {result_last.get('start_date')}")
    print(f"end_date: {result_last.get('end_date')}")
    print(f"working_tomato_nums: {result_last.get('working_tomato_nums')}")
    print(f"study_tomato_nums: {result_last.get('study_tomato_nums')}")
    print(f"word_cloud 数量: {len(result_last.get('word_cloud', []))}")

print("\n" + "=" * 60)
print("3. 测试每年概况 API")
print("=" * 60)

year_str = "2026"
print(f"当前年: {year_str}")

year_service = YearlyCacheCalcService(user_id, year_str)
result = year_service.get_cache_result()
print(f"结果类型: {type(result)}")
print(f"结果键: {list(result.keys()) if result else '空字典'}")
if result:
    print(f"year: {result.get('year')}")
    print(f"working_tomato_nums: {result.get('working_tomato_nums')}")
    print(f"study_tomato_nums: {result.get('study_tomato_nums')}")
    print(f"word_cloud 数量: {len(result.get('word_cloud', []))}")
    print(f"every_week_category_details keys: {result.get('every_week_category_details', {}).keys() if result.get('every_week_category_details') else '无'}")
    print(f"category_rectangle: {result.get('category_rectangle', {}).keys() if result.get('category_rectangle') else '无'}")

print("\n" + "=" * 60)
print("4. 测试多维度分析 API")
print("=" * 60)

multi_analysis = MultiDimensionAnalysis(user_id)
result = multi_analysis.get_time_distribution("2026-04-01", "2026-04-30", "week")
print(f"结果类型: {type(result)}")
print(f"结果键: {list(result.keys()) if result else '空字典'}")
if result:
    print(f"periods: {result.get('periods')}")
    print(f"categories: {result.get('categories')}")
    print(f"total: {result.get('total')}")

print("\n" + "=" * 60)
print("5. 测试趋势分析 API")
print("=" * 60)

trend_analysis = TrendAnalysis(user_id)

# 测试单类别趋势
result = trend_analysis.get_category_trend("学习", "2026-01-01", "2026-04-30", "month")
print(f"\n单类别趋势 (学习, 2026-01 到 2026-04, 按月):")
print(f"结果类型: {type(result)}")
print(f"结果键: {list(result.keys()) if result else '空字典'}")
if result:
    print(f"periods: {result.get('periods')}")
    print(f"hours: {result.get('hours')}")
    print(f"counts: {result.get('counts')}")

# 测试堆叠趋势
result = trend_analysis.get_category_comparison_trend("2026-01-01", "2026-04-30", "month")
print(f"\n堆叠趋势 (2026-01 到 2026-04, 按月):")
print(f"结果类型: {type(result)}")
print(f"结果键: {list(result.keys()) if result else '空字典'}")
if result:
    print(f"periods: {result.get('periods')}")
    print(f"categories: {result.get('categories')}")
    print(f"data keys: {result.get('data', {}).keys() if result.get('data') else '无'}")

# 测试所有类别趋势
result = trend_analysis.get_all_categories_trend("2026-01-01", "2026-04-30", "month")
print(f"\n所有类别趋势 (2026-01 到 2026-04, 按月):")
print(f"结果类型: {type(result)}")
print(f"结果键: {list(result.keys()) if result else '空字典'}")
if result:
    print(f"categories: {result.get('categories')}")
    print(f"data keys: {result.get('data', {}).keys() if result.get('data') else '无'}")

print("\n" + "=" * 60)
print("6. 测试效率评估 API")
print("=" * 60)

efficiency_analysis = EfficiencyAnalysis(user_id)

# 测试单日效率
result = efficiency_analysis.calculate_daily_efficiency("2026-04-15")
print(f"\n单日效率 (2026-04-15):")
print(f"结果类型: {type(result)}")
print(f"结果键: {list(result.keys()) if result else '空字典'}")
if result:
    print(f"date: {result.get('date')}")
    print(f"efficiency_score: {result.get('efficiency_score')}")
    print(f"total_hours: {result.get('total_hours')}")
    print(f"focus percent: {result.get('focus', {}).get('percent')}")

# 测试周期效率
result = efficiency_analysis.calculate_period_efficiency("2026-04-01", "2026-04-30")
print(f"\n周期效率 (2026-04-01 到 2026-04-30):")
print(f"结果类型: {type(result)}")
print(f"结果键: {list(result.keys()) if result else '空字典'}")
if result:
    print(f"daily_efficiency 数量: {len(result.get('daily_efficiency', []))}")
    print(f"period_summary: {result.get('period_summary')}")
    print(f"grade_distribution: {result.get('grade_distribution')}")

print("\n" + "=" * 60)
print("7. 测试报告生成 API")
print("=" * 60)

report_generator = ReportGenerator(user_id)

# 测试周报告
result = report_generator.generate_weekly_report("2026-04-26")
print(f"\n周报告 (参考日期 2026-04-26):")
print(f"结果类型: {type(result)}")
print(f"结果键: {list(result.keys()) if result else '空字典'}")
if result:
    print(f"report_period: {result.get('report_period')}")
    print(f"total_hours: {result.get('total_hours')}")
    print(f"total_records: {result.get('total_records')}")
    print(f"time_distribution 数量: {len(result.get('time_distribution', {}))}")
    print(f"word_cloud 数量: {len(result.get('word_cloud', []))}")
    print(f"conclusions 数量: {len(result.get('conclusions', []))}")

# 测试月报告
result = report_generator.generate_monthly_report("2026-04-01")
print(f"\n月报告 (参考日期 2026-04-01):")
print(f"结果类型: {type(result)}")
print(f"结果键: {list(result.keys()) if result else '空字典'}")
if result:
    print(f"report_period: {result.get('report_period')}")
    print(f"total_hours: {result.get('total_hours')}")
    print(f"total_records: {result.get('total_records')}")
    print(f"time_distribution 数量: {len(result.get('time_distribution', {}))}")
    print(f"word_cloud 数量: {len(result.get('word_cloud', []))}")
    print(f"conclusions 数量: {len(result.get('conclusions', []))}")

print("\n" + "=" * 60)
print("测试完成!")
print("=" * 60)
