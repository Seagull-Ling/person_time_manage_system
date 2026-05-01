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
    var sixMonthsAgo = new Date(today.getFullYear(), today.getMonth() - 6, today.getDate());
    
    var startDefault = sixMonthsAgo.getFullYear() + '-' + 
                      String(sixMonthsAgo.getMonth() + 1).padStart(2, '0') + '-' + 
                      String(sixMonthsAgo.getDate()).padStart(2, '0');
    
    $('#start_date').val(startDefault);
    $('#end_date').val(date_now);
    
    $('#start_date').datepicker({dateFormat: 'yy-mm-dd'});
    $('#end_date').datepicker({dateFormat: 'yy-mm-dd'});
}

function queryTrend() {
    var freq = $('#freq_select').val();
    var category = $('#category_select').val();
    var startDate = $('#start_date').val();
    var endDate = $('#end_date').val();
    
    if (!startDate || !endDate) {
        alert('请选择开始日期和结束日期');
        return;
    }
    
    if (category === 'all') {
        queryAllCategoriesTrend(freq, startDate, endDate);
    } else {
        querySingleCategoryTrend(category, freq, startDate, endDate);
    }
    
    queryComparisonTrend(freq, startDate, endDate);
}

function querySingleCategoryTrend(category, freq, startDate, endDate) {
    var url = "/api/v1/analysis/trend/category/" + encodeURIComponent(category) + "/" + freq + "/" + startDate + "/" + endDate;
    
    $.get(url).done(function(data) {
        renderSingleTrendChart(data);
        renderTrendSummary(data, category);
    });
}

function queryAllCategoriesTrend(freq, startDate, endDate) {
    var url = "/api/v1/analysis/trend/all/" + freq + "/" + startDate + "/" + endDate;
    
    $.get(url).done(function(data) {
        renderAllTrendChart(data);
        renderAllTrendSummary(data);
    });
}

function queryComparisonTrend(freq, startDate, endDate) {
    var url = "/api/v1/analysis/trend/comparison/" + freq + "/" + startDate + "/" + endDate;
    
    $.get(url).done(function(data) {
        renderStackChart(data);
    });
}

function renderSingleTrendChart(data) {
    var chart = echarts.init(document.getElementById('chart_trend'));
    
    if (!data || !data.periods || data.periods.length === 0) {
        chart.setOption({
            title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#ccc' } }
        });
        return;
    }
    
    var option = {
        tooltip: {
            trigger: 'axis',
            formatter: function(params) {
                var result = params[0].axisValue + '<br/>';
                result += '小时数: ' + params[0].data + ' 小时<br/>';
                result += '次数: ' + (data.counts ? data.counts[params[0].dataIndex] : '-') + ' 次';
                return result;
            }
        },
        legend: {
            data: [data.category || '时间趋势'],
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
            boundaryGap: false,
            data: data.periods,
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc' }
        },
        yAxis: {
            type: 'value',
            name: '小时',
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc' }
        },
        series: [
            {
                name: data.category || '时间趋势',
                type: 'line',
                smooth: true,
                symbol: 'circle',
                symbolSize: 8,
                lineStyle: {
                    width: 3,
                    color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
                        { offset: 0, color: '#5470c6' },
                        { offset: 1, color: '#91cc75' }
                    ])
                },
                areaStyle: {
                    color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: 'rgba(84, 112, 198, 0.4)' },
                        { offset: 1, color: 'rgba(84, 112, 198, 0.1)' }
                    ])
                },
                data: data.hours
            }
        ]
    };
    
    if (data.overall_trend) {
        var trendText = data.overall_trend.direction === 'up' ? '上升' : 
                       data.overall_trend.direction === 'down' ? '下降' : '平稳';
        option.title = {
            text: data.category + ' 时间趋势 (' + trendText + ')',
            subtext: '变化率: ' + (data.overall_trend.change_percent > 0 ? '+' : '') + data.overall_trend.change_percent + '%',
            textStyle: { color: '#fff' },
            subtextStyle: { color: data.overall_trend.change_percent >= 0 ? '#91cc75' : '#ee6666' }
        };
    }
    
    chart.setOption(option);
}

function renderAllTrendChart(data) {
    var chart = echarts.init(document.getElementById('chart_trend'));
    
    if (!data || !data.categories || Object.keys(data.categories).length === 0) {
        chart.setOption({
            title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#ccc' } }
        });
        return;
    }
    
    var colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452'];
    var colorIndex = 0;
    
    var series = [];
    var legends = [];
    var periods = null;
    
    for (var cat in data.categories) {
        var catData = data.categories[cat];
        if (!periods && catData.periods) {
            periods = catData.periods;
        }
        
        legends.push(cat);
        series.push({
            name: cat,
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 6,
            lineStyle: { width: 2, color: colors[colorIndex % colors.length] },
            data: catData.hours || []
        });
        colorIndex++;
    }
    
    var option = {
        tooltip: {
            trigger: 'axis'
        },
        legend: {
            data: legends,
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
            boundaryGap: false,
            data: periods || [],
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc' }
        },
        yAxis: {
            type: 'value',
            name: '小时',
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc' }
        },
        series: series
    };
    
    chart.setOption(option);
}

function renderStackChart(data) {
    var chart = echarts.init(document.getElementById('chart_stack'));
    
    if (!data || !data.categories || Object.keys(data.categories).length === 0) {
        chart.setOption({
            title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#ccc' } }
        });
        return;
    }
    
    var colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452'];
    var colorIndex = 0;
    
    var series = [];
    var legends = [];
    
    for (var cat in data.categories) {
        legends.push(cat);
        series.push({
            name: cat,
            type: 'bar',
            stack: 'total',
            emphasis: { focus: 'series' },
            itemStyle: { color: colors[colorIndex % colors.length] },
            data: data.categories[cat].hours || []
        });
        colorIndex++;
    }
    
    var option = {
        tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' }
        },
        legend: {
            data: legends,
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
            data: data.periods || [],
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc' }
        },
        yAxis: {
            type: 'value',
            name: '小时',
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc' }
        },
        series: series
    };
    
    chart.setOption(option);
}

function renderTrendSummary(data, category) {
    var summaryDiv = $('#trend_summary');
    summaryDiv.empty();
    
    if (!data) {
        summaryDiv.append('<p style="color:#ccc;">暂无趋势数据</p>');
        return;
    }
    
    var html = '<div class="panel panel-default" style="background-color:transparent;border-color:#444;">';
    html += '<div class="panel-heading" style="background-color:#062a44;border-color:#444;">';
    html += '<h4 style="color:#fff;">' + category + ' 趋势分析摘要</h4>';
    html += '</div>';
    html += '<div class="panel-body" style="color:#ccc;">';
    
    if (data.periods && data.periods.length > 0) {
        html += '<p><strong>分析周期：</strong>' + data.periods[0] + ' 至 ' + data.periods[data.periods.length - 1] + '</p>';
        
        var totalHours = data.hours ? data.hours.reduce((a, b) => a + b, 0) : 0;
        var avgHours = data.hours && data.hours.length > 0 ? totalHours / data.hours.length : 0;
        
        html += '<p><strong>总时长：</strong>' + totalHours.toFixed(2) + ' 小时</p>';
        html += '<p><strong>平均周期时长：</strong>' + avgHours.toFixed(2) + ' 小时</p>';
        
        if (data.hours && data.hours.length > 0) {
            var maxVal = Math.max(...data.hours);
            var minVal = Math.min(...data.hours);
            html += '<p><strong>最高时长：</strong>' + maxVal.toFixed(2) + ' 小时</p>';
            html += '<p><strong>最低时长：</strong>' + minVal.toFixed(2) + ' 小时</p>';
        }
    }
    
    if (data.overall_trend) {
        var trendColor = data.overall_trend.change_percent >= 0 ? '#91cc75' : '#ee6666';
        var trendText = data.overall_trend.direction === 'up' ? '上升趋势' : 
                       data.overall_trend.direction === 'down' ? '下降趋势' : '平稳趋势';
        
        html += '<p style="margin-top:15px;"><strong style="color:' + trendColor + ';">整体趋势：' + trendText + '</strong></p>';
        html += '<p style="color:' + trendColor + ';">变化率：' + 
                (data.overall_trend.change_percent > 0 ? '+' : '') + 
                data.overall_trend.change_percent + '%</p>';
    }
    
    html += '</div></div>';
    summaryDiv.append(html);
}

function renderAllTrendSummary(data) {
    var summaryDiv = $('#trend_summary');
    summaryDiv.empty();
    
    if (!data || !data.categories) {
        summaryDiv.append('<p style="color:#ccc;">暂无趋势数据</p>');
        return;
    }
    
    var html = '<div class="panel panel-default" style="background-color:transparent;border-color:#444;">';
    html += '<div class="panel-heading" style="background-color:#062a44;border-color:#444;">';
    html += '<h4 style="color:#fff;">各类别趋势摘要</h4>';
    html += '</div>';
    html += '<div class="panel-body" style="color:#ccc;">';
    html += '<table class="table table-condensed" style="color:#ccc;">';
    html += '<thead><tr><th>类别</th><th>总时长(小时)</th><th>平均时长</th><th>趋势</th></tr></thead>';
    html += '<tbody>';
    
    for (var cat in data.categories) {
        var catData = data.categories[cat];
        var totalHours = catData.hours ? catData.hours.reduce((a, b) => a + b, 0) : 0;
        var avgHours = catData.hours && catData.hours.length > 0 ? totalHours / catData.hours.length : 0;
        
        var trendText = '-';
        var trendColor = '#ccc';
        if (catData.overall_trend) {
            trendText = (catData.overall_trend.change_percent > 0 ? '↑' : catData.overall_trend.change_percent < 0 ? '↓' : '→') + 
                        ' ' + Math.abs(catData.overall_trend.change_percent) + '%';
            trendColor = catData.overall_trend.change_percent >= 0 ? '#91cc75' : '#ee6666';
        }
        
        html += '<tr>';
        html += '<td>' + cat + '</td>';
        html += '<td>' + totalHours.toFixed(1) + '</td>';
        html += '<td>' + avgHours.toFixed(1) + '</td>';
        html += '<td style="color:' + trendColor + ';">' + trendText + '</td>';
        html += '</tr>';
    }
    
    html += '</tbody></table>';
    html += '</div></div>';
    summaryDiv.append(html);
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
    
    $('#btn_query').click(queryTrend);
    
    queryTrend();
});
