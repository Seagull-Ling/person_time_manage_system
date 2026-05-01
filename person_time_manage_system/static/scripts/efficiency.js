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

function addMonths(dateStr, months) {
    var d = new Date(dateStr);
    d.setMonth(d.getMonth() + months);
    var month = d.getMonth() + 1;
    var day = d.getDate();
    return d.getFullYear() + '-' + (month < 10 ? '0' : '') + month + '-' + (day < 10 ? '0' : '') + day;
}

function addDays(dateStr, days) {
    var d = new Date(dateStr);
    d.setDate(d.getDate() + days);
    var month = d.getMonth() + 1;
    var day = d.getDate();
    return d.getFullYear() + '-' + (month < 10 ? '0' : '') + month + '-' + (day < 10 ? '0' : '') + day;
}

function initDate() {
    var startDate = addMonths(date_now, -1);
    
    $('#start_date').val(startDate);
    $('#end_date').val(date_now);
    
    $('#id_start').text(startDate);
    $('#id_end').text(date_now);
    
    $('#start_date').datepicker({dateFormat: 'yy-mm-dd'});
    $('#end_date').datepicker({dateFormat: 'yy-mm-dd'});
}

function clearCharts() {
    var charts = ["chart_efficiency_trend", "chart_focus_fragment"];
    for (var i = 0; i < charts.length; i++) {
        var chart = echarts.init(document.getElementById(charts[i]));
        chart.clear();
    }
    $('#efficiency_summary').html('');
    $('#efficiency_distribution').html('');
    $('#efficiency_detail').html('');
}

function queryData() {
    var startDate = $('#start_date').val();
    var endDate = $('#end_date').val();
    
    if (!startDate || !endDate) {
        alert('请选择开始日期和结束日期');
        return;
    }
    
    $('#id_start').text(startDate);
    $('#id_end').text(endDate);
    
    clearCharts();
    
    var trendUrl = "/api/v1/analysis/efficiency/period/" + startDate + "/" + endDate;
    
    $.get(trendUrl, function(data) {
        renderEfficiencyTrend(data);
        renderFocusFragmentChart(data);
        renderEfficiencySummary(data);
        renderEfficiencyDistribution(data);
        renderEfficiencyDetail(data);
    });
}

function renderEfficiencyTrend(data) {
    var chart = echarts.init(document.getElementById('chart_efficiency_trend'));
    
    var dailyEfficiency = data.daily_efficiency || [];
    
    if (dailyEfficiency.length === 0) {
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
    
    var dates = [];
    var scores = [];
    var focusRatios = [];
    var fragmentRatios = [];
    
    for (var i = 0; i < dailyEfficiency.length; i++) {
        var item = dailyEfficiency[i];
        dates.push(item.date);
        scores.push(item.efficiency_score);
        focusRatios.push(item.focus_ratio);
        fragmentRatios.push(item.fragment_ratio);
    }
    
    var option = {
        tooltip: {
            trigger: 'axis',
            formatter: function(params) {
                var result = params[0].axisValue + '<br/>';
                for (var i = 0; i < params.length; i++) {
                    result += params[i].seriesName + ': ' + params[i].data + '<br/>';
                }
                return result;
            }
        },
        legend: {
            data: ['效率评分', '专注占比', '碎片占比'],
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
            data: dates,
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc', rotate: 45 }
        },
        yAxis: {
            type: 'value',
            name: '百分比',
            max: 100,
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc' }
        },
        series: [
            {
                name: '效率评分',
                type: 'line',
                data: scores,
                smooth: true,
                lineStyle: { color: '#5470c6', width: 3 },
                itemStyle: { color: '#5470c6' },
                areaStyle: {
                    color: {
                        type: 'linear',
                        x: 0, y: 0, x2: 0, y2: 1,
                        colorStops: [
                            { offset: 0, color: 'rgba(84, 112, 198, 0.6)' },
                            { offset: 1, color: 'rgba(84, 112, 198, 0.1)' }
                        ]
                    }
                }
            },
            {
                name: '专注占比',
                type: 'line',
                data: focusRatios,
                smooth: true,
                lineStyle: { color: '#91cc75', width: 2 },
                itemStyle: { color: '#91cc75' }
            },
            {
                name: '碎片占比',
                type: 'line',
                data: fragmentRatios,
                smooth: true,
                lineStyle: { color: '#ee6666', width: 2 },
                itemStyle: { color: '#ee6666' }
            }
        ]
    };
    
    chart.setOption(option);
}

function renderFocusFragmentChart(data) {
    var chart = echarts.init(document.getElementById('chart_focus_fragment'));
    
    var periodSummary = data.period_summary || {};
    
    if (!periodSummary.avg_focus_ratio && !periodSummary.avg_fragment_ratio) {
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
            trigger: 'item',
            formatter: '{a} <br/>{b}: {c} ({d}%)'
        },
        legend: {
            orient: 'vertical',
            left: 'left',
            textStyle: { color: '#ccc' },
            top: 20
        },
        series: [
            {
                name: '时间效率',
                type: 'pie',
                radius: ['40%', '70%'],
                avoidLabelOverlap: false,
                itemStyle: {
                    borderRadius: 10,
                    borderColor: '#fff',
                    borderWidth: 2
                },
                label: {
                    show: true,
                    color: '#ccc',
                    formatter: '{b}: {d}%'
                },
                emphasis: {
                    label: {
                        show: true,
                        fontSize: 16,
                        fontWeight: 'bold'
                    }
                },
                data: [
                    { value: periodSummary.avg_focus_ratio || 0, name: '专注时间', itemStyle: { color: '#91cc75' } },
                    { value: periodSummary.avg_fragment_ratio || 0, name: '碎片时间', itemStyle: { color: '#ee6666' } },
                    { value: 100 - (periodSummary.avg_focus_ratio || 0) - (periodSummary.avg_fragment_ratio || 0), name: '其他时间', itemStyle: { color: '#5470c6' } }
                ]
            }
        ]
    };
    
    chart.setOption(option);
}

function renderEfficiencySummary(data) {
    var tbody = $('#efficiency_summary');
    tbody.empty();
    
    var periodSummary = data.period_summary || {};
    var dailyEfficiency = data.daily_efficiency || [];
    
    if (dailyEfficiency.length === 0) {
        tbody.append('<tr><td colspan="2" style="text-align:center;color:#ccc;">暂无数据</td></tr>');
        return;
    }
    
    var row1 = $('<tr></tr>');
    row1.append('<td>分析天数</td>');
    row1.append('<td>' + dailyEfficiency.length + ' 天</td>');
    tbody.append(row1);
    
    var row2 = $('<tr></tr>');
    row2.append('<td>平均效率评分</td>');
    var avgClass = '';
    if (periodSummary.avg_score >= 80) avgClass = 'text-success';
    else if (periodSummary.avg_score >= 60) avgClass = 'text-info';
    else avgClass = 'text-danger';
    row2.append('<td class="' + avgClass + '">' + round(periodSummary.avg_score, 2) + ' 分</td>');
    tbody.append(row2);
    
    var row3 = $('<tr></tr>');
    row3.append('<td>最高效率评分</td>');
    row3.append('<td>' + round(periodSummary.max_score, 2) + ' 分</td>');
    tbody.append(row3);
    
    var row4 = $('<tr></tr>');
    row4.append('<td>最低效率评分</td>');
    row4.append('<td>' + round(periodSummary.min_score, 2) + ' 分</td>');
    tbody.append(row4);
    
    var row5 = $('<tr></tr>');
    row5.append('<td>平均专注占比</td>');
    row5.append('<td>' + round(periodSummary.avg_focus_ratio, 2) + '%</td>');
    tbody.append(row5);
    
    var row6 = $('<tr></tr>');
    row6.append('<td>平均碎片占比</td>');
    row6.append('<td>' + round(periodSummary.avg_fragment_ratio, 2) + '%</td>');
    tbody.append(row6);
}

function renderEfficiencyDistribution(data) {
    var tbody = $('#efficiency_distribution');
    tbody.empty();
    
    var gradeDistribution = data.grade_distribution || {};
    
    if (Object.keys(gradeDistribution).length === 0) {
        tbody.append('<tr><td colspan="2" style="text-align:center;color:#ccc;">暂无数据</td></tr>');
        return;
    }
    
    var gradeNames = {
        'excellent': '优秀 (90-100分)',
        'good': '良好 (80-89分)',
        'average': '一般 (60-79分)',
        'poor': '较差 (0-59分)'
    };
    
    for (var grade in gradeDistribution) {
        var row = $('<tr></tr>');
        row.append('<td>' + (gradeNames[grade] || grade) + '</td>');
        row.append('<td>' + gradeDistribution[grade] + ' 天</td>');
        tbody.append(row);
    }
}

function renderEfficiencyDetail(data) {
    var tbody = $('#efficiency_detail');
    tbody.empty();
    
    var dailyEfficiency = data.daily_efficiency || [];
    
    if (dailyEfficiency.length === 0) {
        tbody.append('<tr><td colspan="4" style="text-align:center;color:#ccc;">暂无数据</td></tr>');
        return;
    }
    
    for (var i = 0; i < dailyEfficiency.length; i++) {
        var item = dailyEfficiency[i];
        var row = $('<tr></tr>');
        row.append('<td>' + item.date + '</td>');
        
        var scoreClass = '';
        if (item.efficiency_score >= 80) scoreClass = 'text-success';
        else if (item.efficiency_score >= 60) scoreClass = 'text-info';
        else scoreClass = 'text-danger';
        row.append('<td class="' + scoreClass + '">' + round(item.efficiency_score, 2) + '</td>');
        
        row.append('<td>' + round(item.focus_ratio, 2) + '%</td>');
        row.append('<td>' + round(item.fragment_ratio, 2) + '%</td>');
        tbody.append(row);
    }
}

function round(num, decimals) {
    if (typeof num !== 'number') return 0;
    return Math.round(num * Math.pow(10, decimals)) / Math.pow(10, decimals);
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
    
    $('#btn_query').click(queryData);
    
    queryData();
});
