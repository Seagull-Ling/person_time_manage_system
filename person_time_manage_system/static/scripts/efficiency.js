var date_now = getNowFormatDate();

function getNowFormatDate() {
    var date = new Date();
    var seperator1 = "-";
    var month = date.getMonth() + 1;
    var strDate = date.getDate();
    if (month >= 1 && month <= 9) {
        month = "0" + month;
    }
    if (strDate >= 0 && strDate <= 9) {
        strDate = "0" + strDate;
    }
    var currentdate = date.getFullYear() + seperator1 + month + seperator1 + strDate;    
    return currentdate;
}

function initDate() {
    var today = new Date();
    var lastWeek = new Date(today.getFullYear(), today.getMonth(), today.getDate() - 7);
    
    var startDefault = lastWeek.getFullYear() + '-' + 
                      String(lastWeek.getMonth() + 1).padStart(2, '0') + '-' + 
                      String(lastWeek.getDate()).padStart(2, '0');
    
    $('#single_date').val(date_now);
    $('#start_date').val(startDefault);
    $('#end_date').val(date_now);
    
    $('#single_date').datepicker({dateFormat: 'yy-mm-dd'});
    $('#start_date').datepicker({dateFormat: 'yy-mm-dd'});
    $('#end_date').datepicker({dateFormat: 'yy-mm-dd'});
    
    toggleAnalysisType();
}

function toggleAnalysisType() {
    var type = $('#analysis_type').val();
    if (type === 'day') {
        $('#label_date').text('选择日期：');
        $('#div_period').hide();
        $('#single_date').parent().show();
    } else {
        $('#label_date').text('周期：');
        $('#div_period').show();
        $('#single_date').parent().hide();
    }
}

function queryEfficiency() {
    var type = $('#analysis_type').val();
    
    if (type === 'day') {
        var dateStr = $('#single_date').val();
        if (!dateStr) {
            alert('请选择日期');
            return;
        }
        queryDailyEfficiency(dateStr);
    } else {
        var startDate = $('#start_date').val();
        var endDate = $('#end_date').val();
        if (!startDate || !endDate) {
            alert('请选择开始日期和结束日期');
            return;
        }
        queryPeriodEfficiency(startDate, endDate);
    }
}

function queryDailyEfficiency(dateStr) {
    var url = "/api/v1/analysis/efficiency/daily/" + dateStr;
    
    $.get(url).done(function(data) {
        renderDailyEfficiency(data);
    });
}

function queryPeriodEfficiency(startDate, endDate) {
    var url = "/api/v1/analysis/efficiency/period/" + startDate + "/" + endDate;
    
    $.get(url).done(function(data) {
        renderPeriodEfficiency(data);
    });
}

function renderDailyEfficiency(data) {
    if (!data || Object.keys(data).length === 0) {
        showNoData();
        return;
    }
    
    renderScoreGauge(data.efficiency_score || 0);
    renderTimePie(data);
    renderFocusDistribution(data.session_analysis);
    renderEfficiencyDetails(data, 'day');
    
    var trendChart = echarts.init(document.getElementById('chart_trend'));
    trendChart.setOption({
        title: { text: '单日分析 - 请选择"周期效率趋势"查看趋势图', 
                  left: 'center', top: 'center', 
                  textStyle: { color: '#ccc', fontSize: 14 } }
    });
}

function renderPeriodEfficiency(data) {
    if (!data || Object.keys(data).length === 0) {
        showNoData();
        return;
    }
    
    renderScoreGauge(data.average_efficiency_score || 0);
    
    if (data.summary) {
        renderTimePieFromSummary(data.summary);
    } else {
        renderEmptyPie();
    }
    
    renderEmptyFocusDist();
    renderEfficiencyTrend(data);
    renderEfficiencyDetails(data, 'period');
}

function showNoData() {
    var charts = ['chart_score', 'chart_pie', 'chart_focus_dist', 'chart_trend'];
    for (var i = 0; i < charts.length; i++) {
        var chart = echarts.init(document.getElementById(charts[i]));
        chart.setOption({
            title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#ccc' } }
        });
    }
    
    $('#efficiency_details').html('<p style="color:#ccc;">暂无效率数据</p>');
}

function renderScoreGauge(score) {
    var chart = echarts.init(document.getElementById('chart_score'));
    
    var scoreColor = score >= 80 ? '#91cc75' : score >= 60 ? '#fac858' : '#ee6666';
    var scoreText = score >= 80 ? '优秀' : score >= 60 ? '良好' : '需要提升';
    
    var option = {
        series: [{
            type: 'gauge',
            startAngle: 180,
            endAngle: 0,
            min: 0,
            max: 100,
            splitNumber: 10,
            itemStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
                    { offset: 0, color: '#ee6666' },
                    { offset: 0.6, color: '#fac858' },
                    { offset: 1, color: '#91cc75' }
                ])
            },
            progress: {
                show: true,
                width: 30
            },
            pointer: {
                show: false
            },
            axisLine: {
                lineStyle: {
                    width: 30,
                    color: [
                        [1, '#333']
                    ]
                }
            },
            axisTick: {
                show: false
            },
            splitLine: {
                show: false
            },
            axisLabel: {
                show: false
            },
            title: {
                show: false
            },
            detail: {
                valueAnimation: true,
                width: '60%',
                lineHeight: 40,
                borderRadius: 8,
                offsetCenter: [0, '-15%'],
                fontSize: 40,
                fontWeight: 'bolder',
                formatter: '{value}',
                color: scoreText
            },
            data: [{
                value: score
            }]
        }],
        graphic: [{
            type: 'text',
            left: 'center',
            top: '65%',
            style: {
                text: scoreText,
                fontSize: 20,
                fill: scoreColor,
                fontWeight: 'bold'
            }
        }]
    };
    
    chart.setOption(option);
}

function renderTimePie(data) {
    var chart = echarts.init(document.getElementById('chart_pie'));
    
    var pieData = [];
    if (data.focus) {
        pieData.push({ name: '专注时间', value: data.focus.hours, itemStyle: { color: '#5470c6' } });
    }
    if (data.rest) {
        pieData.push({ name: '休息时间', value: data.rest.hours, itemStyle: { color: '#91cc75' } });
    }
    if (data.other) {
        pieData.push({ name: '其他时间', value: data.other.hours, itemStyle: { color: '#fac858' } });
    }
    
    if (pieData.length === 0) {
        renderEmptyPie();
        return;
    }
    
    var option = {
        tooltip: {
            trigger: 'item',
            formatter: '{a} <br/>{b}: {c}小时 ({d}%)'
        },
        legend: {
            orient: 'vertical',
            left: 'left',
            textStyle: { color: '#ccc' }
        },
        series: [{
            name: '时间构成',
            type: 'pie',
            radius: ['40%', '70%'],
            avoidLabelOverlap: false,
            itemStyle: {
                borderRadius: 10,
                borderColor: '#062a44',
                borderWidth: 2
            },
            label: {
                show: true,
                formatter: '{b}\n{d}%',
                color: '#fff'
            },
            emphasis: {
                label: {
                    show: true,
                    fontSize: 16,
                    fontWeight: 'bold'
                }
            },
            data: pieData
        }]
    };
    
    chart.setOption(option);
}

function renderTimePieFromSummary(summary) {
    var chart = echarts.init(document.getElementById('chart_pie'));
    
    var pieData = [];
    if (summary.focus) {
        pieData.push({ name: '专注时间', value: summary.focus.hours, itemStyle: { color: '#5470c6' } });
    }
    if (summary.rest) {
        pieData.push({ name: '休息时间', value: summary.rest.hours, itemStyle: { color: '#91cc75' } });
    }
    if (summary.other) {
        pieData.push({ name: '其他时间', value: summary.other.hours, itemStyle: { color: '#fac858' } });
    }
    
    if (pieData.length === 0) {
        renderEmptyPie();
        return;
    }
    
    var option = {
        tooltip: {
            trigger: 'item',
            formatter: '{a} <br/>{b}: {c}小时 ({d}%)'
        },
        legend: {
            orient: 'vertical',
            left: 'left',
            textStyle: { color: '#ccc' }
        },
        series: [{
            name: '时间构成',
            type: 'pie',
            radius: ['40%', '70%'],
            avoidLabelOverlap: false,
            itemStyle: {
                borderRadius: 10,
                borderColor: '#062a44',
                borderWidth: 2
            },
            label: {
                show: true,
                formatter: '{b}\n{d}%',
                color: '#fff'
            },
            emphasis: {
                label: {
                    show: true,
                    fontSize: 16,
                    fontWeight: 'bold'
                }
            },
            data: pieData
        }]
    };
    
    chart.setOption(option);
}

function renderEmptyPie() {
    var chart = echarts.init(document.getElementById('chart_pie'));
    chart.setOption({
        title: { text: '暂无时间构成数据', left: 'center', top: 'center', textStyle: { color: '#ccc' } }
    });
}

function renderFocusDistribution(sessionAnalysis) {
    var chart = echarts.init(document.getElementById('chart_focus_dist'));
    
    if (!sessionAnalysis || !sessionAnalysis.focus_distribution) {
        renderEmptyFocusDist();
        return;
    }
    
    var periods = [];
    var values = [];
    
    for (var i = 0; i < sessionAnalysis.focus_distribution.length; i++) {
        periods.push(sessionAnalysis.focus_distribution[i].period);
        values.push(sessionAnalysis.focus_distribution[i].minutes);
    }
    
    var option = {
        tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' }
        },
        grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            containLabel: true
        },
        xAxis: {
            type: 'category',
            data: periods,
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc', rotate: 45 }
        },
        yAxis: {
            type: 'value',
            name: '分钟',
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc' }
        },
        series: [{
            type: 'bar',
            data: values,
            itemStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    { offset: 0, color: '#5470c6' },
                    { offset: 1, color: '#91cc75' }
                ])
            }
        }]
    };
    
    chart.setOption(option);
}

function renderEmptyFocusDist() {
    var chart = echarts.init(document.getElementById('chart_focus_dist'));
    chart.setOption({
        title: { text: '请选择"单日效率分析"查看专注时段分布', 
                  left: 'center', top: 'center', 
                  textStyle: { color: '#ccc', fontSize: 12 } }
    });
}

function renderEfficiencyTrend(data) {
    var chart = echarts.init(document.getElementById('chart_trend'));
    
    if (!data.daily_trend || !data.daily_trend.dates || data.daily_trend.dates.length === 0) {
        chart.setOption({
            title: { text: '暂无趋势数据', left: 'center', top: 'center', textStyle: { color: '#ccc' } }
        });
        return;
    }
    
    var option = {
        tooltip: {
            trigger: 'axis'
        },
        legend: {
            data: ['效率评分', '专注占比'],
            textStyle: { color: '#ccc' }
        },
        grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            containLabel: true
        },
        xAxis: {
            type: 'category',
            data: data.daily_trend.dates,
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc' }
        },
        yAxis: [
            {
                type: 'value',
                name: '评分',
                min: 0,
                max: 100,
                axisLine: { lineStyle: { color: '#ccc' } },
                axisLabel: { color: '#ccc' }
            },
            {
                type: 'value',
                name: '占比(%)',
                min: 0,
                max: 100,
                axisLine: { lineStyle: { color: '#ccc' } },
                axisLabel: { color: '#ccc' }
            }
        ],
        series: [
            {
                name: '效率评分',
                type: 'line',
                smooth: true,
                symbol: 'circle',
                symbolSize: 8,
                lineStyle: { width: 3, color: '#5470c6' },
                areaStyle: {
                    color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: 'rgba(84, 112, 198, 0.4)' },
                        { offset: 1, color: 'rgba(84, 112, 198, 0.1)' }
                    ])
                },
                data: data.daily_trend.efficiency_scores
            },
            {
                name: '专注占比',
                type: 'line',
                smooth: true,
                yAxisIndex: 1,
                symbol: 'circle',
                symbolSize: 6,
                lineStyle: { width: 2, color: '#91cc75' },
                data: data.daily_trend.focus_percents
            }
        ]
    };
    
    chart.setOption(option);
}

function renderEfficiencyDetails(data, type) {
    var detailsDiv = $('#efficiency_details');
    detailsDiv.empty();
    
    var html = '<div class="row">';
    
    if (type === 'day') {
        html += '<div class="col-md-6">';
        html += '<div class="panel panel-default" style="background-color:transparent;border-color:#444;">';
        html += '<div class="panel-heading" style="background-color:#062a44;border-color:#444;">';
        html += '<h4 style="color:#fff;">会话分析</h4></div>';
        html += '<div class="panel-body" style="color:#ccc;">';
        
        if (data.session_analysis) {
            html += '<p><strong>专注会话数：</strong>' + data.session_analysis.focus_sessions + ' 次</p>';
            html += '<p><strong>平均专注时长：</strong>' + data.session_analysis.avg_focus_minutes + ' 分钟</p>';
            html += '<p><strong>碎片会话数：</strong><span style="color:#ee6666;">' + data.session_analysis.fragment_sessions + ' 次</span></p>';
            html += '<p><strong>长专注会话数：</strong><span style="color:#91cc75;">' + data.session_analysis.long_focus_sessions + ' 次</span></p>';
        }
        
        html += '</div></div></div>';
        
        html += '<div class="col-md-6">';
        html += '<div class="panel panel-default" style="background-color:transparent;border-color:#444;">';
        html += '<div class="panel-heading" style="background-color:#062a44;border-color:#444;">';
        html += '<h4 style="color:#fff;">时间详情</h4></div>';
        html += '<div class="panel-body" style="color:#ccc;">';
        
        if (data.total_hours) {
            html += '<p><strong>总记录时长：</strong>' + data.total_hours + ' 小时</p>';
        }
        if (data.focus) {
            html += '<p><strong>专注时间：</strong>' + data.focus.hours + ' 小时 (' + data.focus.percent + '%)</p>';
        }
        if (data.rest) {
            html += '<p><strong>休息时间：</strong>' + data.rest.hours + ' 小时 (' + data.rest.percent + '%)</p>';
        }
        if (data.other) {
            html += '<p><strong>其他时间：</strong>' + data.other.hours + ' 小时 (' + data.other.percent + '%)</p>';
        }
        
        html += '</div></div></div>';
        
    } else {
        html += '<div class="col-md-4">';
        html += '<div class="panel panel-default" style="background-color:transparent;border-color:#444;">';
        html += '<div class="panel-heading" style="background-color:#062a44;border-color:#444;">';
        html += '<h4 style="color:#fff;">周期概况</h4></div>';
        html += '<div class="panel-body" style="color:#ccc;">';
        
        if (data.start_date) {
            html += '<p><strong>分析周期：</strong>' + data.start_date + ' 至 ' + data.end_date + '</p>';
        }
        if (data.days_analyzed) {
            html += '<p><strong>分析天数：</strong>' + data.days_analyzed + ' 天</p>';
        }
        if (data.summary && data.summary.total_hours) {
            html += '<p><strong>总记录时长：</strong>' + data.summary.total_hours + ' 小时</p>';
        }
        
        html += '</div></div></div>';
        
        html += '<div class="col-md-4">';
        html += '<div class="panel panel-default" style="background-color:transparent;border-color:#444;">';
        html += '<div class="panel-heading" style="background-color:#062a44;border-color:#444;">';
        html += '<h4 style="color:#fff;">效率评分</h4></div>';
        html += '<div class="panel-body" style="color:#ccc;">';
        
        if (data.average_efficiency_score !== undefined) {
            var scoreColor = data.average_efficiency_score >= 80 ? '#91cc75' : 
                           data.average_efficiency_score >= 60 ? '#fac858' : '#ee6666';
            var scoreText = data.average_efficiency_score >= 80 ? '优秀' : 
                          data.average_efficiency_score >= 60 ? '良好' : '需要提升';
            
            html += '<p style="font-size:32px;color:' + scoreColor + ';font-weight:bold;text-align:center;">' + 
                    data.average_efficiency_score + ' 分</p>';
            html += '<p style="text-align:center;color:' + scoreColor + ';">' + scoreText + '</p>';
        }
        
        if (data.summary) {
            html += '<p><strong>专注占比：</strong>' + (data.summary.focus ? data.summary.focus.percent : 0) + '%</p>';
            html += '<p><strong>休息占比：</strong>' + (data.summary.rest ? data.summary.rest.percent : 0) + '%</p>';
        }
        
        html += '</div></div></div>';
        
        html += '<div class="col-md-4">';
        html += '<div class="panel panel-default" style="background-color:transparent;border-color:#444;">';
        html += '<div class="panel-heading" style="background-color:#062a44;border-color:#444;">';
        html += '<h4 style="color:#fff;">改进建议</h4></div>';
        html += '<div class="panel-body" style="color:#ccc;">';
        
        if (data.recommendations && data.recommendations.length > 0) {
            for (var i = 0; i < data.recommendations.length; i++) {
                var rec = data.recommendations[i];
                var recColor = rec.level === 'high' ? '#ee6666' : 
                              rec.level === 'medium' ? '#fac858' : '#91cc75';
                html += '<p style="color:' + recColor + ';"><strong>' + rec.title + '：</strong>' + rec.content + '</p>';
            }
        } else {
            html += '<p>暂无建议</p>';
        }
        
        html += '</div></div></div>';
    }
    
    html += '</div>';
    detailsDiv.append(html);
}

function signOut() {
    var auth2 = gapi.auth2.getAuthInstance();
    auth2.signOut().then(function () {
        console.log('User signed out.');
        window.location.href = "/logout";
    });
}

function onLoad() {
    gapi.load('auth2', function() {
        gapi.auth2.init();
    });
}

$(function() {
    initDate();
    onLoad();
    
    $('#analysis_type').change(toggleAnalysisType);
    $('#btn_query').click(queryEfficiency);
    
    queryEfficiency();
});
