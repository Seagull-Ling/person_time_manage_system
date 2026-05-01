#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time : 2026-05-01
# @Author : Time Analysis System
# @File : AnalysisTools.py
# @Software: PyCharm

from datetime import datetime, timedelta
import pandas as pd
from tools import SqlTools, DateTools


class MultiDimensionAnalysis:
    """
    多维度时间分析工具类
    支持按年、月、周、日查看时间分布，并支持对比分析
    """

    def __init__(self, user_id):
        self.user_id = user_id

    def get_time_distribution(self, start_date, end_date, freq='day'):
        """
        获取指定时间范围内的时间分布
        :param start_date: 开始日期 'YYYY-MM-DD'
        :param end_date: 结束日期 'YYYY-MM-DD'
        :param freq: 时间频率 'day', 'week', 'month', 'year'
        :return: 时间分布数据
        """
        details_df = SqlTools.get_everyday_cache_df(self.user_id, start_date, end_date)
        
        if details_df is None or details_df.empty:
            return {}
        
        if freq == 'day':
            return self._group_by_day(details_df)
        elif freq == 'week':
            return self._group_by_week(details_df)
        elif freq == 'month':
            return self._group_by_month(details_df)
        elif freq == 'year':
            return self._group_by_year(details_df)
        else:
            return {}

    def _group_by_day(self, df):
        """按天分组"""
        result = {}
        grouped = df.groupby(['date_str', 'category'])
        
        for (date_str, category), group in grouped:
            if date_str not in result:
                result[date_str] = {}
            result[date_str][category] = {
                'minutes': int(group['during'].sum()),
                'hours': round(group['during'].sum() / 60, 2),
                'count': int(group['nums'].sum())
            }
        
        return result

    def _group_by_week(self, df):
        """按周分组"""
        result = {}
        df['week_key'] = df['week_start_str'] + '~' + df['week_end_str']
        grouped = df.groupby(['week_key', 'week_start_str', 'week_end_str', 'category'])
        
        for (week_key, week_start, week_end, category), group in grouped:
            if week_key not in result:
                result[week_key] = {
                    'week_start': week_start,
                    'week_end': week_end,
                    'categories': {}
                }
            result[week_key]['categories'][category] = {
                'minutes': int(group['during'].sum()),
                'hours': round(group['during'].sum() / 60, 2),
                'count': int(group['nums'].sum())
            }
        
        return result

    def _group_by_month(self, df):
        """按月分组"""
        result = {}
        grouped = df.groupby(['month_str', 'category'])
        
        for (month_str, category), group in grouped:
            if month_str not in result:
                result[month_str] = {}
            result[month_str][category] = {
                'minutes': int(group['during'].sum()),
                'hours': round(group['during'].sum() / 60, 2),
                'count': int(group['nums'].sum())
            }
        
        return result

    def _group_by_year(self, df):
        """按年分组"""
        result = {}
        grouped = df.groupby(['year_str', 'category'])
        
        for (year_str, category), group in grouped:
            if year_str not in result:
                result[year_str] = {}
            result[year_str][category] = {
                'minutes': int(group['during'].sum()),
                'hours': round(group['during'].sum() / 60, 2),
                'count': int(group['nums'].sum())
            }
        
        return result

    def compare_periods(self, period1_start, period1_end, period2_start, period2_end, freq='day'):
        """
        对比两个时间段的时间分布
        :return: 对比数据
        """
        period1_data = self.get_time_distribution(period1_start, period1_end, freq)
        period2_data = self.get_time_distribution(period2_start, period2_end, freq)
        
        all_categories = set()
        for period_data in [period1_data, period2_data]:
            for date_key, categories in period_data.items():
                if isinstance(categories, dict):
                    if 'categories' in categories:
                        all_categories.update(categories['categories'].keys())
                    else:
                        all_categories.update(categories.keys())
        
        comparison = {
            'period1': {
                'start': period1_start,
                'end': period1_end,
                'data': period1_data
            },
            'period2': {
                'start': period2_start,
                'end': period2_end,
                'data': period2_data
            },
            'categories': list(all_categories),
            'summary': self._calculate_comparison_summary(period1_data, period2_data, all_categories)
        }
        
        return comparison

    def _calculate_comparison_summary(self, data1, data2, categories):
        """计算对比摘要"""
        summary = {}
        
        for category in categories:
            total1 = 0
            total2 = 0
            
            for date_key, cat_data in data1.items():
                if isinstance(cat_data, dict):
                    if 'categories' in cat_data:
                        if category in cat_data['categories']:
                            total1 += cat_data['categories'][category]['minutes']
                    else:
                        if category in cat_data:
                            total1 += cat_data[category]['minutes']
            
            for date_key, cat_data in data2.items():
                if isinstance(cat_data, dict):
                    if 'categories' in cat_data:
                        if category in cat_data['categories']:
                            total2 += cat_data['categories'][category]['minutes']
                    else:
                        if category in cat_data:
                            total2 += cat_data[category]['minutes']
            
            if total1 > 0:
                change_percent = round((total2 - total1) / total1 * 100, 2)
            else:
                change_percent = 0 if total2 == 0 else 100
            
            summary[category] = {
                'period1_minutes': total1,
                'period1_hours': round(total1 / 60, 2),
                'period2_minutes': total2,
                'period2_hours': round(total2 / 60, 2),
                'change_minutes': total2 - total1,
                'change_percent': change_percent
            }
        
        return summary


class TrendAnalysis:
    """
    时间趋势分析工具类
    分析各类时间的长期变化趋势
    """

    def __init__(self, user_id):
        self.user_id = user_id

    def get_category_trend(self, category, start_date, end_date, freq='month'):
        """
        获取某一类别的时间趋势
        :param category: 类别名称
        :param start_date: 开始日期
        :param end_date: 结束日期
        :param freq: 时间频率 'week', 'month', 'year'
        :return: 趋势数据
        """
        details_df = SqlTools.get_everyday_cache_df(self.user_id, start_date, end_date)
        
        if details_df is None or details_df.empty:
            return {}
        
        category_df = details_df[details_df['category'] == category]
        
        if category_df.empty:
            return {}
        
        if freq == 'week':
            category_df['period'] = category_df['week_start_str']
        elif freq == 'month':
            category_df['period'] = category_df['month_str']
        elif freq == 'year':
            category_df['period'] = category_df['year_str']
        else:
            category_df['period'] = category_df['date_str']
        
        grouped = category_df.groupby('period').agg({
            'during': 'sum',
            'nums': 'sum'
        }).reset_index()
        
        grouped = grouped.sort_values('period')
        
        trend_data = {
            'category': category,
            'freq': freq,
            'start_date': start_date,
            'end_date': end_date,
            'periods': grouped['period'].tolist(),
            'minutes': grouped['during'].astype(int).tolist(),
            'hours': (grouped['during'] / 60).round(2).tolist(),
            'counts': grouped['nums'].astype(int).tolist()
        }
        
        if len(trend_data['periods']) >= 2:
            first_val = trend_data['minutes'][0]
            last_val = trend_data['minutes'][-1]
            if first_val > 0:
                trend_data['overall_trend'] = {
                    'direction': 'up' if last_val > first_val else 'down' if last_val < first_val else 'stable',
                    'change_percent': round((last_val - first_val) / first_val * 100, 2),
                    'change_minutes': last_val - first_val
                }
            else:
                trend_data['overall_trend'] = {
                    'direction': 'up' if last_val > 0 else 'stable',
                    'change_percent': 100 if last_val > 0 else 0,
                    'change_minutes': last_val
                }
        
        return trend_data

    def get_all_categories_trend(self, start_date, end_date, freq='month'):
        """
        获取所有类别的时间趋势
        """
        details_df = SqlTools.get_everyday_cache_df(self.user_id, start_date, end_date)
        
        if details_df is None or details_df.empty:
            return {}
        
        categories = details_df['category'].unique().tolist()
        
        all_trends = {
            'freq': freq,
            'start_date': start_date,
            'end_date': end_date,
            'categories': {}
        }
        
        for category in categories:
            trend = self.get_category_trend(category, start_date, end_date, freq)
            if trend:
                all_trends['categories'][category] = trend
        
        return all_trends

    def get_category_comparison_trend(self, start_date, end_date, freq='month'):
        """
        获取各类别对比的趋势数据，用于堆叠图展示
        """
        details_df = SqlTools.get_everyday_cache_df(self.user_id, start_date, end_date)
        
        if details_df is None or details_df.empty:
            return {}
        
        if freq == 'week':
            details_df['period'] = details_df['week_start_str']
        elif freq == 'month':
            details_df['period'] = details_df['month_str']
        elif freq == 'year':
            details_df['period'] = details_df['year_str']
        else:
            details_df['period'] = details_df['date_str']
        
        pivot = details_df.pivot_table(
            index='period',
            columns='category',
            values='during',
            aggfunc='sum',
            fill_value=0
        ).reset_index()
        
        pivot = pivot.sort_values('period')
        
        result = {
            'freq': freq,
            'start_date': start_date,
            'end_date': end_date,
            'periods': pivot['period'].tolist(),
            'categories': {}
        }
        
        for col in pivot.columns:
            if col != 'period':
                result['categories'][col] = {
                    'minutes': pivot[col].astype(int).tolist(),
                    'hours': (pivot[col] / 60).round(2).tolist()
                }
        
        return result


class EfficiencyAnalysis:
    """
    时间效率评估工具类
    计算专注时间占比、碎片时间比例等指标
    """

    def __init__(self, user_id):
        self.user_id = user_id
        self.focus_categories = ['学习', '工作']
        self.rest_categories = ['睡觉', '娱乐', '运动']

    def calculate_daily_efficiency(self, date_str):
        """
        计算某一天的时间效率
        """
        details_df = SqlTools.get_time_details_df(self.user_id, date_str, date_str)
        
        if details_df is None or details_df.empty:
            return {}
        
        total_minutes = details_df['during'].sum()
        
        if total_minutes == 0:
            return {}
        
        focus_minutes = details_df[details_df['category'].isin(self.focus_categories)]['during'].sum()
        rest_minutes = details_df[details_df['category'].isin(self.rest_categories)]['during'].sum()
        other_minutes = total_minutes - focus_minutes - rest_minutes
        
        session_counts = self._analyze_session_pattern(details_df)
        
        efficiency = {
            'date': date_str,
            'total_minutes': int(total_minutes),
            'total_hours': round(total_minutes / 60, 2),
            'focus': {
                'minutes': int(focus_minutes),
                'hours': round(focus_minutes / 60, 2),
                'percent': round(focus_minutes / total_minutes * 100, 2)
            },
            'rest': {
                'minutes': int(rest_minutes),
                'hours': round(rest_minutes / 60, 2),
                'percent': round(rest_minutes / total_minutes * 100, 2)
            },
            'other': {
                'minutes': int(other_minutes),
                'hours': round(other_minutes / 60, 2),
                'percent': round(other_minutes / total_minutes * 100, 2)
            },
            'session_analysis': session_counts
        }
        
        efficiency['efficiency_score'] = self._calculate_efficiency_score(efficiency)
        
        return efficiency

    def _analyze_session_pattern(self, df):
        """分析会话模式 - 计算专注时段和碎片时段"""
        focus_df = df[df['category'].isin(self.focus_categories)].copy()
        
        if focus_df.empty:
            return {
                'focus_sessions': 0,
                'avg_focus_minutes': 0,
                'fragment_sessions': 0,
                'long_focus_sessions': 0,
                'focus_distribution': []
            }
        
        focus_df = focus_df.sort_values(['date_str', 'start_time'])
        
        sessions = []
        for _, row in focus_df.iterrows():
            sessions.append({
                'start': row['start_time'],
                'end': row['end_time'],
                'minutes': row['during']
            })
        
        avg_focus = focus_df['during'].mean() if len(focus_df) > 0 else 0
        long_sessions = len(focus_df[focus_df['during'] >= 60])
        fragment_sessions = len(focus_df[focus_df['during'] < 30])
        
        distribution = []
        for i in range(0, 24, 3):
            hour_start = f"{i:02d}:00:00"
            hour_end = f"{i+3:02d}:00:00" if i+3 < 24 else "23:59:59"
            
            period_df = focus_df[
                (focus_df['start_time'] >= hour_start) & 
                (focus_df['start_time'] < hour_end)
            ]
            distribution.append({
                'period': f"{i:02d}:00-{i+3:02d}:00",
                'minutes': int(period_df['during'].sum()) if not period_df.empty else 0
            })
        
        return {
            'focus_sessions': len(sessions),
            'avg_focus_minutes': round(avg_focus, 2),
            'fragment_sessions': fragment_sessions,
            'long_focus_sessions': long_sessions,
            'focus_distribution': distribution
        }

    def _calculate_efficiency_score(self, efficiency):
        """计算效率评分（0-100分）"""
        score = 0
        
        focus_percent = efficiency['focus']['percent']
        if focus_percent >= 40:
            score += 40
        elif focus_percent >= 30:
            score += 30
        elif focus_percent >= 20:
            score += 20
        else:
            score += 10
        
        session = efficiency['session_analysis']
        if session['focus_sessions'] > 0:
            avg_focus = session['avg_focus_minutes']
            if avg_focus >= 60:
                score += 30
            elif avg_focus >= 45:
                score += 25
            elif avg_focus >= 30:
                score += 20
            else:
                score += 10
        
        if session['fragment_sessions'] == 0 and session['focus_sessions'] > 0:
            score += 15
        elif session['focus_sessions'] > 0:
            fragment_ratio = session['fragment_sessions'] / session['focus_sessions']
            if fragment_ratio <= 0.2:
                score += 15
            elif fragment_ratio <= 0.4:
                score += 10
            else:
                score += 5
        
        if session['long_focus_sessions'] >= 3:
            score += 15
        elif session['long_focus_sessions'] >= 2:
            score += 10
        elif session['long_focus_sessions'] >= 1:
            score += 5
        
        return min(score, 100)

    def calculate_period_efficiency(self, start_date, end_date):
        """计算一段时间内的效率趋势"""
        date_list = DateTools.gen_day_list_between(start_date, end_date)
        
        daily_efficiencies = []
        for date_str in date_list:
            eff = self.calculate_daily_efficiency(date_str)
            if eff:
                daily_efficiencies.append(eff)
        
        if not daily_efficiencies:
            return {}
        
        total_focus = sum(e['focus']['minutes'] for e in daily_efficiencies)
        total_rest = sum(e['rest']['minutes'] for e in daily_efficiencies)
        total_other = sum(e['other']['minutes'] for e in daily_efficiencies)
        total_minutes = total_focus + total_rest + total_other
        
        avg_score = sum(e['efficiency_score'] for e in daily_efficiencies) / len(daily_efficiencies)
        
        period_efficiency = {
            'start_date': start_date,
            'end_date': end_date,
            'days_analyzed': len(daily_efficiencies),
            'summary': {
                'total_minutes': int(total_minutes),
                'total_hours': round(total_minutes / 60, 2),
                'focus': {
                    'minutes': int(total_focus),
                    'hours': round(total_focus / 60, 2),
                    'percent': round(total_focus / total_minutes * 100, 2) if total_minutes > 0 else 0
                },
                'rest': {
                    'minutes': int(total_rest),
                    'hours': round(total_rest / 60, 2),
                    'percent': round(total_rest / total_minutes * 100, 2) if total_minutes > 0 else 0
                },
                'other': {
                    'minutes': int(total_other),
                    'hours': round(total_other / 60, 2),
                    'percent': round(total_other / total_minutes * 100, 2) if total_minutes > 0 else 0
                }
            },
            'average_efficiency_score': round(avg_score, 2),
            'daily_trend': {
                'dates': [e['date'] for e in daily_efficiencies],
                'efficiency_scores': [e['efficiency_score'] for e in daily_efficiencies],
                'focus_percents': [e['focus']['percent'] for e in daily_efficiencies]
            },
            'recommendations': self._generate_recommendations(daily_efficiencies)
        }
        
        return period_efficiency

    def _generate_recommendations(self, daily_efficiencies):
        """生成效率改进建议"""
        recommendations = []
        
        if not daily_efficiencies:
            return recommendations
        
        avg_score = sum(e['efficiency_score'] for e in daily_efficiencies) / len(daily_efficiencies)
        
        if avg_score < 40:
            recommendations.append({
                'level': 'high',
                'title': '效率需要提升',
                'content': '您的时间效率评分较低，建议增加专注时间（学习/工作）的比例。'
            })
        elif avg_score < 70:
            recommendations.append({
                'level': 'medium',
                'title': '效率有提升空间',
                'content': '您的时间效率处于中等水平，可以尝试延长单次专注时间。'
            })
        else:
            recommendations.append({
                'level': 'low',
                'title': '效率良好',
                'content': '您的时间效率表现良好，继续保持！'
            })
        
        fragment_count = sum(e['session_analysis']['fragment_sessions'] for e in daily_efficiencies)
        total_sessions = sum(e['session_analysis']['focus_sessions'] for e in daily_efficiencies)
        
        if total_sessions > 0 and fragment_count / total_sessions > 0.4:
            recommendations.append({
                'level': 'high',
                'title': '减少碎片时间',
                'content': '您的专注时段较为碎片化，建议使用番茄工作法，每次专注25-45分钟。'
            })
        
        return recommendations


class ReportGenerator:
    """
    报告生成器
    生成每周/每月时间使用报告
    """

    def __init__(self, user_id):
        self.user_id = user_id
        self.multi_dim = MultiDimensionAnalysis(user_id)
        self.trend = TrendAnalysis(user_id)
        self.efficiency = EfficiencyAnalysis(user_id)

    def generate_weekly_report(self, week_start_date):
        """生成周报告"""
        week_start, week_end = DateTools.calc_week_begin_end_date(week_start_date)
        
        prev_week_start = (datetime.strptime(week_start, '%Y-%m-%d') - timedelta(days=7)).strftime('%Y-%m-%d')
        prev_week_start, prev_week_end = DateTools.calc_week_begin_end_date(prev_week_start)
        
        time_distribution = self.multi_dim.get_time_distribution(week_start, week_end, 'day')
        comparison = self.multi_dim.compare_periods(
            prev_week_start, prev_week_end,
            week_start, week_end,
            'week'
        )
        
        efficiency = self.efficiency.calculate_period_efficiency(week_start, week_end)
        
        categories_trend = self.trend.get_category_comparison_trend(
            (datetime.strptime(week_start, '%Y-%m-%d') - timedelta(days=84)).strftime('%Y-%m-%d'),
            week_end,
            'week'
        )
        
        report = {
            'report_type': 'weekly',
            'period': {
                'start': week_start,
                'end': week_end
            },
            'time_distribution': time_distribution,
            'week_comparison': comparison,
            'efficiency_analysis': efficiency,
            'trend_analysis': categories_trend,
            'summary': self._generate_summary(time_distribution, comparison, efficiency, 'weekly'),
            'generated_at': DateTools.get_now_time_str()
        }
        
        return report

    def generate_monthly_report(self, month_str):
        """生成月报告"""
        month_start, month_end = DateTools.calc_month_begin_end_date(month_str + '-01')
        
        prev_month_date = (datetime.strptime(month_start, '%Y-%m-%d') - timedelta(days=1)).strftime('%Y-%m-%d')
        prev_month_start, prev_month_end = DateTools.calc_month_begin_end_date(prev_month_date)
        
        time_distribution = self.multi_dim.get_time_distribution(month_start, month_end, 'week')
        comparison = self.multi_dim.compare_periods(
            prev_month_start, prev_month_end,
            month_start, month_end,
            'month'
        )
        
        efficiency = self.efficiency.calculate_period_efficiency(month_start, month_end)
        
        categories_trend = self.trend.get_category_comparison_trend(
            (datetime.strptime(month_start, '%Y-%m-%d') - timedelta(days=365)).strftime('%Y-%m-%d'),
            month_end,
            'month'
        )
        
        report = {
            'report_type': 'monthly',
            'period': {
                'start': month_start,
                'end': month_end
            },
            'time_distribution': time_distribution,
            'month_comparison': comparison,
            'efficiency_analysis': efficiency,
            'trend_analysis': categories_trend,
            'summary': self._generate_summary(time_distribution, comparison, efficiency, 'monthly'),
            'generated_at': DateTools.get_now_time_str()
        }
        
        return report

    def _generate_summary(self, distribution, comparison, efficiency, report_type):
        """生成报告摘要"""
        summary = {
            'key_insights': [],
            'conclusions': []
        }
        
        if 'summary' in comparison:
            for category, data in comparison['summary'].items():
                if data['change_percent'] > 20:
                    summary['key_insights'].append({
                        'category': category,
                        'type': 'increase',
                        'message': f"{category}时间较上期增加了{data['change_percent']}%",
                        'change': data['change_percent']
                    })
                elif data['change_percent'] < -20:
                    summary['key_insights'].append({
                        'category': category,
                        'type': 'decrease',
                        'message': f"{category}时间较上期减少了{abs(data['change_percent'])}%",
                        'change': data['change_percent']
                    })
        
        if efficiency and 'average_efficiency_score' in efficiency:
            score = efficiency['average_efficiency_score']
            if score >= 80:
                summary['conclusions'].append({
                    'title': '效率优秀',
                    'content': f'本周期效率评分为{score}分，时间利用效率非常高！',
                    'level': 'excellent'
                })
            elif score >= 60:
                summary['conclusions'].append({
                    'title': '效率良好',
                    'content': f'本周期效率评分为{score}分，时间利用效率处于良好水平。',
                    'level': 'good'
                })
            else:
                summary['conclusions'].append({
                    'title': '效率需要提升',
                    'content': f'本周期效率评分为{score}分，建议关注时间利用效率。',
                    'level': 'needs_improvement'
                })
        
        if efficiency and 'recommendations' in efficiency:
            for rec in efficiency['recommendations']:
                summary['conclusions'].append({
                    'title': rec['title'],
                    'content': rec['content'],
                    'level': rec['level']
                })
        
        return summary
