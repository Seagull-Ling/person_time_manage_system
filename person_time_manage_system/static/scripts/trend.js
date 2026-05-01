var date_now = getNowFormatDate()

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

function addDays(dateStr, days) {
    var d = new Date(dateStr);
    d.setDate(d.getDate() + days);
    var month = d.getMonth() + 1;
    var day = d.getDate();
    return d.getFullYear() + '-' + (month < 10 ? '0' : '') + month + '-' + (day < 10 ? '0' : '') + day;
}

function addMonths(dateStr, months) {
    var d = new Date(dateStr);
    d.setMonth(d.getMonth() + months);
    var month = d.getMonth() + 1;
    var day = d.getDate();
    return d.getFullYear() + '-' + (month < 10 ? '0' : '') + month + '-' + (day < 10 ? '0' : '') + day;
}

function initDate() {
    var today = new Date();
    
    var startDate = addMonths(date_now, -6);
    
    $('#start_date').val(startDate);
    $('#end_date').val(date_now);
    
    $('#id_freq').text('按月');
    $('#id_category').text('学习');
    $('#id_start').text(startDate);
    $('#id_end').text(date_now);
    
    $('#start_date').datepicker({dateFormat: 'yy-mm-dd'});
    $('#end_date').datepicker({dateFormat: 'yy-mm-dd'});
}

function clearCharts() {
    var charts = ["chart_category_trend", "chart_stacked", "chart_all_trend"];
    for (var i = 0; i < charts.length; i++) {
        var chart = echarts.init(document.getElementById(charts[i]));
        chart.clear();
    }
    $('#trend_summary').html('');
    $('#trend_detail').html('');
}

function queryData() {
    var freq = $('#freq_select').val();
    var category = $('#category_select').val();
    var startDate = $('#start_date').val();
    var endDate = $('#end_date').val();
    
    if (!startDate || !endDate) {
        alert('请选择开始日期和结束日期');
        return;
    }
    
    var freqText = freq === 'week' ? '按周' : '按月';
    $('#id_freq').text(freqText);
    $('#id_category').text(category);
    $('#id_start').text(startDate);
    $('#id_end').text(endDate);
    
    clearCharts();
    
    var categoryUrl = "/api/v1/analysis/trend/category/" + encodeURIComponent(category) + "/" + freq + "/" + startDate + "/" + endDate;
    var comparisonUrl = "/api/v1/analysis/trend/comparison/" + freq + "/" + startDate + "/" + endDate;
    var allTrendUrl = "/api/v1/analysis/trend/all/" + freq + "/" + startDate + "/" + endDate;
    
    $.when(
        $.get(categoryUrl),
        $.get(comparisonUrl),
        $.get(allTrendUrl)
    ).done(function(categoryData, comparisonData, allTrendData) {
        renderCategoryTrend(categoryData[0]);
        renderStackedChart(comparisonData[0]);
        renderAllTrendChart(allTrendData[0]);
        renderTrendSummary(categoryData[0]);
        renderTrendDetail(categoryData[0]);
    });
}

function renderCategoryTrend(data) {
    var chart = echarts.init(document.getElementById('chart_category_trend'));
    
    var periods = data.periods || [];
    var hours = data.hours || [];
    var minutes = data.minutes || [];
    
    if (periods.length === 0) {
        var option = {
            title: {
                text: '暂无数据',
                x: 'center',
                y: 'center',
                textStyle: { color: '#61d2f7', fontSize: 18 }
            }
        };
        chart.setOption(option);
        return;
    }
    
    var option = {
        tooltip: {
            trigger: 'axis',
            formatter: function(params) {
                return params[0].axisValue + '<br/>' + params[0].seriesName + ': ' + params[0].data + ' 小时';
            }
        },
        legend: {
            data: [data.category || '时间趋势'],
            textStyle: { color: '#ccc' },
            top: 10
        },
        grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            top: 60,
            containLabel: true
        },
        xAxis: {
            type: 'category',
            boundaryGap: false,
            data: periods,
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc', rotate: 45 }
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
                stack: 'Total',
                data: hours,
                smooth: true,
                lineStyle: { color: '#5470c6', width: 3 },
                areaStyle: {
                    color: {
                        type: 'linear',
                        x: 0, y: 0, x2: 0, y2: 1,
                        colorStops: [
                            { offset: 0, color: 'rgba(84, 112, 198, 0.8)' },
                            { offset: 1, color: 'rgba(84, 112, 198, 0.1)' }
                        ]
                    }
                },
                itemStyle: { color: '#5470c6' }
            }
        ]
    };
    
    chart.setOption(option);
}

function renderStackedChart(data) {
    var chart = echarts.init(document.getElementById('chart_stacked'));
    
    var periods = data.periods || [];
    var categories = data.categories || [];
    var chartData = data.data || {};
    
    if (periods.length === 0 || categories.length === 0) {
        var option = {
            title: {
                text: '暂无数据',
                x: 'center',
                y: 'center',
                textStyle: { color: '#61d2f7', fontSize: 18 }
            }
        };
        chart.setOption(option);
        return;
    }
    
    var colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4'];
    var seriesData = [];
    
    for (var i = 0; i < categories.length; i++) {
        var cat = categories[i];
        seriesData.push({
            name: cat,
            type: 'line',
            stack: 'Total',
            areaStyle: {},
            data: chartData[cat] ? chartData[cat].hours : []
        });
    }
    
    var option = {
        tooltip: {
            trigger: 'axis'
        },
        legend: {
            data: categories,
            textStyle: { color: '#ccc' },
            top: 10
        },
        grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            top: 60,
            containLabel: true
        },
        xAxis: {
            type: 'category',
            boundaryGap: false,
            data: periods,
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc', rotate: 45 }
        },
        yAxis: {
            type: 'value',
            name: '小时',
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc' }
        },
        color: colors,
        series: seriesData
    };
    
    chart.setOption(option);
}

function renderAllTrendChart(data) {
    var chart = echarts.init(document.getElementById('chart_all_trend'));
    
    var categories = data.categories || [];
    var trendData = data.data || {};
    
    if (categories.length === 0) {
        var option = {
            title: {
                text: '暂无数据',
                x: 'center',
                y: 'center',
                textStyle: { color: '#61d2f7', fontSize: 18 }
            }
        };
        chart.setOption(option);
        return;
    }
    
    var colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4'];
    var seriesData = [];
    
    for (var i = 0; i < categories.length; i++) {
        var cat = categories[i];
        var catTrend = trendData[cat] || { hours: [], periods: [] };
        seriesData.push({
            name: cat,
            type: 'line',
            data: catTrend.hours || [],
            smooth: true
        });
    }
    
    var firstCat = categories[0];
    var xAxisData = (trendData[firstCat] && trendData[firstCat].periods) ? trendData[firstCat].periods : [];
    
    var option = {
        tooltip: {
            trigger: 'axis'
        },
        legend: {
            data: categories,
            textStyle: { color: '#ccc' },
            top: 10
        },
        grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            top: 60,
            containLabel: true
        },
        xAxis: {
            type: 'category',
            boundaryGap: false,
            data: xAxisData,
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc', rotate: 45 }
        },
        yAxis: {
            type: 'value',
            name: '小时',
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc' }
        },
        color: colors,
        series: seriesData
    };
    
    chart.setOption(option);
}

function renderTrendSummary(data) {
    var tbody = $('#trend_summary');
    tbody.empty();
    
    var overallTrend = data.overall_trend || {};
    var periods = data.periods || [];
    var hours = data.hours || [];
    
    if (periods.length === 0) {
        tbody.append('<tr><td colspan="2" style="text-align:center;color:#ccc;">暂无数据</td></tr>');
        return;
    }
    
    var totalHours = 0;
    var totalMinutes = 0;
    for (var i = 0; i < hours.length; i++) {
        totalHours += hours[i];
        if (data.minutes && data.minutes[i]) {
            totalMinutes += data.minutes[i];
        }
    }
    
    var row1 = $('<tr></tr>');
    row1.append('<td>分析类别</td>');
    row1.append('<td>' + (data.category || '-') + '</td>');
    tbody.append(row1);
    
    var row2 = $('<tr></tr>');
    row2.append('<td>周期数</td>');
    row2.append('<td>' + periods.length + '</td>');
    tbody.append(row2);
    
    var row3 = $('<tr></tr>');
    row3.append('<td>总时长(小时)</td>');
    row3.append('<td>' + round(totalHours, 2) + '</td>');
    tbody.append(row3);
    
    var row4 = $('<tr></tr>');
    row4.append('<td>平均每周期(小时)</td>');
    row4.append('<td>' + round(totalHours / periods.length, 2) + '</td>');
    tbody.append(row4);
    
    if (overallTrend.direction) {
        var trendText = '';
        var trendClass = '';
        if (overallTrend.direction === 'up') {
            trendText = '上升 ' + overallTrend.change_percent + '%';
            trendClass = 'text-success';
        } else if (overallTrend.direction === 'down') {
            trendText = '下降 ' + Math.abs(overallTrend.change_percent) + '%';
            trendClass = 'text-danger';
        } else {
            trendText = '持平';
            trendClass = '';
        }
        
        var row5 = $('<tr></tr>');
        row5.append('<td>整体趋势</td>');
        row5.append('<td class="' + trendClass + '">' + trendText + '</td>');
        tbody.append(row5);
    }
}

function round(num, decimals) {
    return Math.round(num * Math.pow(10, decimals)) / Math.pow(10, decimals);
}

function renderTrendDetail(data) {
    var tbody = $('#trend_detail');
    tbody.empty();
    
    var periods = data.periods || [];
    var hours = data.hours || [];
    var counts = data.counts || [];
    
    if (periods.length === 0) {
        tbody.append('<tr><td colspan="3" style="text-align:center;color:#ccc;">暂无数据</td></tr>');
        return;
    }
    
    for (var i = 0; i < periods.length; i++) {
        var row = $('<tr></tr>');
        row.append('<td>' + periods[i] + '</td>');
        row.append('<td>' + (hours[i] || 0) + '</td>');
        row.append('<td>' + (counts[i] || 0) + '</td>');
        tbody.append(row);
    }
}

function signOut() {
    var auth2 = gapi.auth2.getAuthInstance();
    auth2.signOut().then(function () {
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
    
    $('#freq_select').change(function() {
        var freq = $(this).val();
        var startDate = null;
        
        if (freq === 'week') {
            startDate = addMonths(date_now, -3);
        } else {
            startDate = addMonths(date_now, -6);
        }
        
        $('#start_date').val(startDate);
        $('#end_date').val(date_now);
        $('#id_start').text(startDate);
        $('#id_end').text(date_now);
    });
    
    $('#btn_query').click(queryData);
    
    queryData();
});
