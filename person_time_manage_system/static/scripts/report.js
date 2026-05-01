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

function initDate() {
    $('#ref_date').val(date_now);
    $('#id_ref_date').text(date_now);
    
    $('#ref_date').datepicker({dateFormat: 'yy-mm-dd'});
}

function clearCharts() {
    var charts = ["chart_pie", "chart_comparison"];
    for (var i = 0; i < charts.length; i++) {
        var chart = echarts.init(document.getElementById(charts[i]));
        chart.clear();
    }
    var wordCloudDiv = document.getElementById('chart_wordcloud');
    if (wordCloudDiv) {
        wordCloudDiv.innerHTML = '';
    }
    $('#report_summary').html('');
    $('#report_conclusions').html('');
    $('#report_detail').html('');
    $('#report_trend').html('');
}

function generateReport() {
    var reportType = $('#report_type').val();
    var refDate = $('#ref_date').val();
    
    if (!refDate) {
        alert('请选择参考日期');
        return;
    }
    
    var typeText = reportType === 'weekly' ? '周报' : '月报';
    $('#id_report_type').text(typeText);
    $('#id_ref_date').text(refDate);
    
    clearCharts();
    
    var url = reportType === 'weekly' 
        ? '/api/v1/report/weekly/' + refDate
        : '/api/v1/report/monthly/' + refDate;
    
    $.get(url, function(data) {
        renderReportPieChart(data);
        renderWordCloud(data);
        renderComparisonChart(data);
        renderReportSummary(data);
        renderReportConclusions(data);
        renderReportDetail(data);
        renderReportTrend(data);
    });
}

function renderReportPieChart(data) {
    var chart = echarts.init(document.getElementById('chart_pie'));
    
    var timeDistribution = data.time_distribution || {};
    
    if (Object.keys(timeDistribution).length === 0) {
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
    var pieData = [];
    var colorIndex = 0;
    
    for (var category in timeDistribution) {
        var item = timeDistribution[category];
        pieData.push({
            value: item.hours,
            name: category,
            itemStyle: { color: colors[colorIndex % colors.length] }
        });
        colorIndex++;
    }
    
    var option = {
        tooltip: {
            trigger: 'item',
            formatter: function(params) {
                var percent = data.time_distribution[params.name] 
                    ? data.time_distribution[params.name].percentage : 0;
                return params.name + '<br/>时长: ' + params.value + ' 小时<br/>占比: ' + round(percent, 2) + '%';
            }
        },
        legend: {
            top: 'bottom',
            textStyle: { color: '#ccc' }
        },
        series: [
            {
                name: '时间分布',
                type: 'pie',
                radius: ['40%', '70%'],
                avoidLabelOverlap: false,
                itemStyle: {
                    borderRadius: 10,
                    borderColor: '#081832',
                    borderWidth: 2
                },
                label: {
                    show: true,
                    color: '#ccc',
                    formatter: '{b}: {c}小时'
                },
                emphasis: {
                    label: {
                        show: true,
                        fontSize: 16,
                        fontWeight: 'bold'
                    }
                },
                data: pieData
            }
        ]
    };
    
    chart.setOption(option);
}

function renderWordCloud(data) {
    var container = document.getElementById('chart_wordcloud');
    if (!container) return;
    
    container.innerHTML = '';
    
    var wordCloud = data.word_cloud || [];
    
    if (wordCloud.length === 0) {
        container.innerHTML = '<div style="text-align:center;color:#61d2f7;padding-top:100px;font-size:18px;">暂无词云数据</div>';
        return;
    }
    
    var colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc'];
    
    var maxCount = 0;
    for (var i = 0; i < wordCloud.length; i++) {
        if (wordCloud[i].count > maxCount) {
            maxCount = wordCloud[i].count;
        }
    }
    
    var html = '<div style="width:100%;height:100%;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;padding:20px;box-sizing:border-box;">';
    
    for (var i = 0; i < wordCloud.length; i++) {
        var word = wordCloud[i];
        var fontSize = 14 + (word.count / maxCount) * 26;
        var colorIndex = Math.floor(Math.random() * colors.length);
        var rotation = (Math.random() - 0.5) * 40;
        
        html += '<span style="font-size:' + fontSize + 'px;' +
            'color:' + colors[colorIndex] + ';' +
            'margin:10px;' +
            'transform:rotate(' + rotation + 'deg);' +
            'display:inline-block;' +
            'font-weight:' + (word.count > maxCount * 0.5 ? 'bold' : 'normal') + ';' +
            'cursor:pointer;" ' +
            'title="' + word.word + ': ' + word.count + '次">' +
            word.word + '</span>';
    }
    
    html += '</div>';
    container.innerHTML = html;
}

function renderComparisonChart(data) {
    var chart = echarts.init(document.getElementById('chart_comparison'));
    
    var comparison = data.comparison_with_previous || {};
    
    if (!comparison.current_period || Object.keys(comparison.current_period).length === 0) {
        var option = {
            title: {
                text: '暂无对比数据',
                x: 'center',
                y: 'center',
                textStyle: { color: '#61d2f7', fontSize: 18 }
            }
        };
        chart.setOption(option);
        return;
    }
    
    var currentData = comparison.current_period || {};
    var previousData = comparison.previous_period || {};
    
    var categories = [];
    var currentHours = [];
    var previousHours = [];
    
    for (var cat in currentData) {
        categories.push(cat);
        currentHours.push(currentData[cat].hours || 0);
        previousHours.push(previousData[cat] ? previousData[cat].hours : 0);
    }
    
    var option = {
        tooltip: {
            trigger: 'axis',
            axisPointer: {
                type: 'shadow'
            }
        },
        legend: {
            data: ['本期', '上期'],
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
            type: 'value',
            name: '小时',
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc' }
        },
        yAxis: {
            type: 'category',
            data: categories,
            axisLine: { lineStyle: { color: '#ccc' } },
            axisLabel: { color: '#ccc' }
        },
        series: [
            {
                name: '本期',
                type: 'bar',
                data: currentHours,
                itemStyle: { color: '#5470c6' }
            },
            {
                name: '上期',
                type: 'bar',
                data: previousHours,
                itemStyle: { color: '#91cc75' }
            }
        ]
    };
    
    chart.setOption(option);
}

function renderReportSummary(data) {
    var tbody = $('#report_summary');
    tbody.empty();
    
    var reportPeriod = data.report_period || {};
    var totalHours = data.total_hours || 0;
    var totalMinutes = data.total_minutes || 0;
    
    var row1 = $('<tr></tr>');
    row1.append('<td>报告类型</td>');
    row1.append('<td>' + (reportPeriod.report_type === 'weekly' ? '周报' : '月报') + '</td>');
    tbody.append(row1);
    
    var row2 = $('<tr></tr>');
    row2.append('<td>开始日期</td>');
    row2.append('<td>' + (reportPeriod.start_date || '-') + '</td>');
    tbody.append(row2);
    
    var row3 = $('<tr></tr>');
    row3.append('<td>结束日期</td>');
    row3.append('<td>' + (reportPeriod.end_date || '-') + '</td>');
    tbody.append(row3);
    
    var row4 = $('<tr></tr>');
    row4.append('<td>总时长</td>');
    row4.append('<td>' + round(totalHours, 2) + ' 小时</td>');
    tbody.append(row4);
    
    var row5 = $('<tr></tr>');
    row5.append('<td>记录条数</td>');
    row5.append('<td>' + (data.total_records || 0) + ' 条</td>');
    tbody.append(row5);
}

function renderReportConclusions(data) {
    var tbody = $('#report_conclusions');
    tbody.empty();
    
    var conclusions = data.conclusions || [];
    
    if (conclusions.length === 0) {
        tbody.append('<tr><td style="text-align:center;color:#ccc;">暂无结论</td></tr>');
        return;
    }
    
    for (var i = 0; i < conclusions.length; i++) {
        var row = $('<tr></tr>');
        var conclusion = conclusions[i];
        var text = '';
        
        if (typeof conclusion === 'string') {
            text = conclusion;
        } else if (conclusion.category) {
            if (conclusion.change_direction === 'increase') {
                text = conclusion.category + '时间增加了 ' + round(conclusion.change_hours, 2) + ' 小时';
            } else if (conclusion.change_direction === 'decrease') {
                text = conclusion.category + '时间减少了 ' + round(Math.abs(conclusion.change_hours), 2) + ' 小时';
            } else if (conclusion.is_top_category) {
                text = '时间投入最多的是：' + conclusion.category + ' (' + round(conclusion.hours, 2) + ' 小时)';
            }
        }
        
        row.append('<td style="padding:8px 15px;">' + text + '</td>');
        tbody.append(row);
    }
}

function renderReportDetail(data) {
    var tbody = $('#report_detail');
    tbody.empty();
    
    var timeDistribution = data.time_distribution || {};
    
    if (Object.keys(timeDistribution).length === 0) {
        tbody.append('<tr><td colspan="3" style="text-align:center;color:#ccc;">暂无数据</td></tr>');
        return;
    }
    
    for (var category in timeDistribution) {
        var item = timeDistribution[category];
        var row = $('<tr></tr>');
        row.append('<td>' + category + '</td>');
        row.append('<td>' + round(item.hours, 2) + '</td>');
        row.append('<td>' + round(item.percentage, 2) + '%</td>');
        tbody.append(row);
    }
}

function renderReportTrend(data) {
    var tbody = $('#report_trend');
    tbody.empty();
    
    var comparison = data.comparison_with_previous || {};
    var trends = comparison.trends || [];
    
    if (trends.length === 0) {
        tbody.append('<tr><td colspan="3" style="text-align:center;color:#ccc;">暂无趋势数据</td></tr>');
        return;
    }
    
    for (var i = 0; i < trends.length; i++) {
        var trend = trends[i];
        var row = $('<tr></tr>');
        row.append('<td>' + trend.category + '</td>');
        
        var directionText = '';
        var directionClass = '';
        if (trend.change_direction === 'increase') {
            directionText = '上升 ▲';
            directionClass = 'text-success';
        } else if (trend.change_direction === 'decrease') {
            directionText = '下降 ▼';
            directionClass = 'text-danger';
        } else {
            directionText = '持平';
            directionClass = 'text-info';
        }
        
        row.append('<td class="' + directionClass + '">' + directionText + '</td>');
        row.append('<td>' + round(trend.change_hours, 2) + '</td>');
        tbody.append(row);
    }
}

function round(num, decimals) {
    if (typeof num !== 'number') return 0;
    return Math.round(num * Math.pow(10, decimals)) / Math.pow(10, decimals);
}

function printReport() {
    window.print();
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
    
    $('#btn_generate').click(generateReport);
    $('#btn_print').click(printReport);
    
    generateReport();
});
