#!/usr/bin/env python
# -*- coding: utf-8 -*-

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
            return {'periods': [], 'categories': [], 'total': {}}
        
        return self._aggregate_by_freq(details_df, freq)

    def _aggregate_by_freq(self, df, freq):
        """按指定频率聚合数据"""
        if df.empty:
            return {'periods': [], 'categories': [], 'total': {}}
        
        if freq == 'day':
            df['period'] = df['date_str']
        elif freq == 'week':
            df['period'] = df['week_start_str']
        elif freq == 'month':
            df['period'] = df['month_str']
        elif freq == 'year':
            df['period'] = df['year_str']
        else:
            df['period'] = df['date_str']
        
        grouped = df.groupby(['period', 'category']).agg({
            'during': 'sum',
            'nums': 'sum'
        }).reset_index()
        
        periods = sorted(grouped['period'].unique().tolist())
        categories = sorted(grouped['category'].unique().tolist())
        
        result = {
            'periods': periods,
            'categories': categories,
            'data': {},
            'total': {}
        }
        
        for category in categories:
            result['data'][category] = []
            for period in periods:
                mask = (grouped['period'] == period) & (grouped['category'] == category)
                if mask.any():
                    minutes = int(grouped[mask]['during'].iloc[0])
                    count = int(grouped[mask]['nums'].iloc[0])
                else:
                    minutes = 0
                    count = 0
                result['data'][category].append({
                    'minutes': minutes,
                    'hours': round(minutes / 60, 2),
                    'count': count
                })
        
        total_by_category = df.groupby('category').agg({
            'during': 'sum',
            'nums': 'sum'
        }).reset_index()
        
        for _, row in total_by_category.iterrows():
            result['total'][row['category']] = {
                'minutes': int(row['during']),
                'hours': round(row['during'] / 60, 2),
                'count': int(row['nums'])
            }
        
        return result

    def compare_periods(self, period1_start, period1_end, period2_start, period2_end, freq='day'):
        """
        对比两个时间段的时间分布
        :return: 对比数据
        """
        period1_data = self.get_time_distribution(period1_start, period1_end, freq)
        period2_data = self.get_time_distribution(period2_start, period2_end, freq)
        
        all_categories = set(period1_data.get('total', {}).keys())
        all_categories.update(period2_data.get('total', {}).keys())
        all_categories = sorted(list(all_categories))
        
        comparison = {
            'period1': {
                'start': period1_start,
                'end': period1_end,
                'total': period1_data.get('total', {})
            },
            'period2': {
                'start': period2_start,
                'end': period2_end,
                'total': period2_data.get('total', {})
            },
            'categories': all_categories,
            'summary': {}
        }
        
        for category in all_categories:
            p1_total = period1_data.get('total', {}).get(category, {'minutes': 0, 'hours': 0})
            p2_total = period2_data.get('total', {}).get(category, {'minutes': 0, 'hours': 0})
            
            p1_minutes = p1_total.get('minutes', 0)
            p2_minutes = p2_total.get('minutes', 0)
            
            if p1_minutes > 0:
                change_percent = round((p2_minutes - p1_minutes) / p1_minutes * 100, 2)
            else:
                change_percent = 100 if p2_minutes > 0 else 0
            
            comparison['summary'][category] = {
                'period1_minutes': p1_minutes,
                'period1_hours': round(p1_minutes / 60, 2),
                'period2_minutes': p2_minutes,
                'period2_hours': round(p2_minutes / 60, 2),
                'change_minutes': p2_minutes - p1_minutes,
                'change_percent': change_percent
            }
        
        return comparison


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
        """
        details_df = SqlTools.get_everyday_cache_df(self.user_id, start_date, end_date)
        
        if details_df is None or details_df.empty:
            return {'category': category, 'freq': freq, 'periods': [], 'minutes': [], 'hours': [], 'counts': []}
        
        category_df = details_df[details_df['category'] == category]
        
        if category_df.empty:
            return {'category': category, 'freq': freq, 'periods': [], 'minutes': [], 'hours': [], 'counts': []}
        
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
        
        return trend_data

    def get_all_categories_trend(self, start_date, end_date, freq='month'):
        """
        获取所有类别的时间趋势
        """
        details_df = SqlTools.get_everyday_cache_df(self.user_id, start_date, end_date)
        
        if details_df is None or details_df.empty:
            return {'freq': freq, 'start_date': start_date, 'end_date': end_date, 'categories': []}
        
        categories = sorted(details_df['category'].unique().tolist())
        
        all_trends = {
            'freq': freq,
            'start_date': start_date,
            'end_date': end_date,
            'categories': categories,
            'data': {}
        }
        
        for category in categories:
            trend = self.get_category_trend(category, start_date, end_date, freq)
            all_trends['data'][category] = trend
        
        return all_trends

    def get_category_comparison_trend(self, start_date, end_date, freq='month'):
        """
        获取各类别对比的趋势数据，用于堆叠图展示
        """
        details_df = SqlTools.get_everyday_cache_df(self.user_id, start_date, end_date)
        
        if details_df is None or details_df.empty:
            return {'freq': freq, 'start_date': start_date, 'end_date': end_date, 'periods': [], 'categories': []}
        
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
        
        categories = [col for col in pivot.columns if col != 'period']
        
        result = {
            'freq': freq,
            'start_date': start_date,
            'end_date': end_date,
            'periods': pivot['period'].tolist(),
            'categories': categories,
            'data': {}
        }
        
        for col in categories:
            result['data'][col] = {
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
        
        total_minutes = int(details_df['during'].sum())
        
        if total_minutes == 0:
            return {}
        
        focus_minutes = int(details_df[details_df['category'].isin(self.focus_categories)]['during'].sum())
        rest_minutes = int(details_df[details_df['category'].isin(self.rest_categories)]['during'].sum())
        other_minutes = total_minutes - focus_minutes - rest_minutes
        
        session_analysis = self._analyze_session_pattern(details_df)
        
        efficiency = {
            'date': date_str,
            'total_minutes': total_minutes,
            'total_hours': round(total_minutes / 60, 2),
            'focus': {
                'minutes': focus_minutes,
                'hours': round(focus_minutes / 60, 2),
                'percent': round(focus_minutes / total_minutes * 100, 2) if total_minutes > 0 else 0
            },
            'rest': {
                'minutes': rest_minutes,
                'hours': round(rest_minutes / 60, 2),
                'percent': round(rest_minutes / total_minutes * 100, 2) if total_minutes > 0 else 0
            },
            'other': {
                'minutes': other_minutes,
                'hours': round(other_minutes / 60, 2),
                'percent': round(other_minutes / total_minutes * 100, 2) if total_minutes > 0 else 0
            },
            'session_analysis': session_analysis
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
        
        avg_focus = float(focus_df['during'].mean()) if len(focus_df) > 0 else 0
        long_sessions = int(len(focus_df[focus_df['during'] >= 60]))
        fragment_sessions = int(len(focus_df[focus_df['during'] < 30]))
        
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
            'focus_sessions': int(len(focus_df)),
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
            
            if session['fragment_sessions'] == 0:
                score += 15
            else:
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
        """计算一段时间内的效率趋势 - 返回前端期望的格式"""
        date_list = DateTools.gen_day_list_between(start_date, end_date)
        
        daily_efficiencies = []
        for date_str in date_list:
            eff = self.calculate_daily_efficiency(date_str)
            if eff:
                daily_efficiencies.append(eff)
        
        if not daily_efficiencies:
            return {
                'daily_efficiency': [],
                'period_summary': {
                    'avg_score': 0,
                    'max_score': 0,
                    'min_score': 0,
                    'avg_focus_ratio': 0,
                    'avg_fragment_ratio': 0
                },
                'grade_distribution': {}
            }
        
        daily_efficiency = []
        scores = []
        focus_ratios = []
        fragment_ratios = []
        
        for eff in daily_efficiencies:
            focus_ratio = eff.get('focus', {}).get('percent', 0)
            
            session = eff.get('session_analysis', {})
            fragment_ratio = 0
            if session.get('focus_sessions', 0) > 0:
                fragment_ratio = (session.get('fragment_sessions', 0) / session.get('focus_sessions', 1)) * 100
            
            daily_efficiency.append({
                'date': eff.get('date', ''),
                'efficiency_score': eff.get('efficiency_score', 0),
                'focus_ratio': round(focus_ratio, 2),
                'fragment_ratio': round(fragment_ratio, 2)
            })
            
            scores.append(eff.get('efficiency_score', 0))
            focus_ratios.append(focus_ratio)
            fragment_ratios.append(fragment_ratio)
        
        grade_distribution = {
            'excellent': 0,
            'good': 0,
            'average': 0,
            'poor': 0
        }
        
        for score in scores:
            if score >= 90:
                grade_distribution['excellent'] += 1
            elif score >= 80:
                grade_distribution['good'] += 1
            elif score >= 60:
                grade_distribution['average'] += 1
            else:
                grade_distribution['poor'] += 1
        
        period_summary = {
            'avg_score': round(sum(scores) / len(scores), 2) if scores else 0,
            'max_score': max(scores) if scores else 0,
            'min_score': min(scores) if scores else 0,
            'avg_focus_ratio': round(sum(focus_ratios) / len(focus_ratios), 2) if focus_ratios else 0,
            'avg_fragment_ratio': round(sum(fragment_ratios) / len(fragment_ratios), 2) if fragment_ratios else 0
        }
        
        return {
            'daily_efficiency': daily_efficiency,
            'period_summary': period_summary,
            'grade_distribution': grade_distribution
        }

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

    def generate_weekly_report(self, ref_date):
        """生成周报告 - 返回前端期望的格式"""
        week_start, week_end = DateTools.calc_week_begin_end_date(ref_date)
        
        prev_week_start = (datetime.strptime(week_start, '%Y-%m-%d') - timedelta(days=7)).strftime('%Y-%m-%d')
        prev_week_start, prev_week_end = DateTools.calc_week_begin_end_date(prev_week_start)
        
        time_distribution = self.multi_dim.get_time_distribution(week_start, week_end, 'day')
        comparison = self.multi_dim.compare_periods(
            prev_week_start, prev_week_end,
            week_start, week_end,
            'week'
        )
        
        word_cloud = self._get_word_cloud(week_start, week_end)
        
        return self._format_report(
            report_type='weekly',
            start_date=week_start,
            end_date=week_end,
            time_distribution=time_distribution,
            comparison=comparison,
            word_cloud=word_cloud
        )

    def generate_monthly_report(self, ref_date):
        """生成月报告 - 返回前端期望的格式"""
        month_start, month_end = DateTools.calc_month_begin_end_date(ref_date)
        
        prev_month_date = (datetime.strptime(month_start, '%Y-%m-%d') - timedelta(days=1)).strftime('%Y-%m-%d')
        prev_month_start, prev_month_end = DateTools.calc_month_begin_end_date(prev_month_date)
        
        time_distribution = self.multi_dim.get_time_distribution(month_start, month_end, 'week')
        comparison = self.multi_dim.compare_periods(
            prev_month_start, prev_month_end,
            month_start, month_end,
            'month'
        )
        
        word_cloud = self._get_word_cloud(month_start, month_end)
        
        return self._format_report(
            report_type='monthly',
            start_date=month_start,
            end_date=month_end,
            time_distribution=time_distribution,
            comparison=comparison,
            word_cloud=word_cloud
        )

    def _format_report(self, report_type, start_date, end_date, time_distribution, comparison, word_cloud):
        """格式化为前端期望的报告数据格式"""
        total = time_distribution.get('total', {})
        total_minutes = sum(item.get('minutes', 0) for item in total.values()) if total else 0
        total_hours = round(total_minutes / 60, 2) if total_minutes > 0 else 0
        total_records = sum(item.get('count', 0) for item in total.values()) if total else 0
        
        formatted_time_distribution = {}
        for category, item in total.items():
            percentage = (item.get('minutes', 0) / total_minutes * 100) if total_minutes > 0 else 0
            formatted_time_distribution[category] = {
                'hours': item.get('hours', 0),
                'percentage': round(percentage, 2)
            }
        
        formatted_word_cloud = []
        for item in word_cloud:
            formatted_word_cloud.append({
                'word': item.get('name', ''),
                'count': item.get('value', 0)
            })
        
        comparison_with_previous = {
            'current_period': {},
            'previous_period': {},
            'trends': []
        }
        
        comp_summary = comparison.get('summary', {})
        for category, item in comp_summary.items():
            comparison_with_previous['current_period'][category] = {
                'hours': item.get('period2_hours', 0)
            }
            comparison_with_previous['previous_period'][category] = {
                'hours': item.get('period1_hours', 0)
            }
            
            change_hours = item.get('change_minutes', 0) / 60
            if item.get('change_hours') is not None:
                change_hours = item.get('change_hours', 0)
            
            change_direction = 'stable'
            if change_hours > 0.01:
                change_direction = 'increase'
            elif change_hours < -0.01:
                change_direction = 'decrease'
            
            comparison_with_previous['trends'].append({
                'category': category,
                'change_direction': change_direction,
                'change_hours': round(change_hours, 2)
            })
        
        conclusions = []
        for category, item in comp_summary.items():
            change_percent = item.get('change_percent', 0)
            if abs(change_percent) > 20:
                if change_percent > 0:
                    conclusions.append({
                        'category': category,
                        'change_direction': 'increase',
                        'change_hours': round(item.get('change_minutes', 0) / 60, 2),
                        'is_top_category': False
                    })
                else:
                    conclusions.append({
                        'category': category,
                        'change_direction': 'decrease',
                        'change_hours': round(item.get('change_minutes', 0) / 60, 2),
                        'is_top_category': False
                    })
        
        if formatted_time_distribution:
            sorted_categories = sorted(
                formatted_time_distribution.items(),
                key=lambda x: x[1]['hours'],
                reverse=True
            )
            if sorted_categories:
                top_category, top_data = sorted_categories[0]
                conclusions.append({
                    'category': top_category,
                    'hours': top_data['hours'],
                    'is_top_category': True
                })
        
        return {
            'report_period': {
                'report_type': report_type,
                'start_date': start_date,
                'end_date': end_date
            },
            'time_distribution': formatted_time_distribution,
            'word_cloud': formatted_word_cloud,
            'comparison_with_previous': comparison_with_previous,
            'total_hours': total_hours,
            'total_records': total_records,
            'conclusions': conclusions
        }

    def _get_word_cloud(self, start_date, end_date):
        """获取词云数据"""
        details_df = SqlTools.get_everyday_cache_df(self.user_id, start_date, end_date)
        
        if details_df is None or details_df.empty:
            return []
        
        word_cloud_texts = details_df['word_cloud'].dropna().tolist()
        
        if not word_cloud_texts:
            return []
        
        word_freq = {}
        for text in word_cloud_texts:
            if text:
                words = str(text).split(',')
                for word in words:
                    word = word.strip()
                    if word:
                        word_freq[word] = word_freq.get(word, 0) + 1
        
        word_cloud_data = [{'name': k, 'value': v} for k, v in word_freq.items()]
        word_cloud_data.sort(key=lambda x: x['value'], reverse=True)
        
        return word_cloud_data[:50]
