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
    var year = today.getFullYear();
    var month = today.getMonth() + 1;
    var monthStr = year + '-' + String(month).padStart(2, '0');
    
    $('#report_date').val(monthStr);
    
    updateDatePicker();
}

function updateDatePicker() {
    var type = $('#report_type').val();
    
    if (type === 'weekly') {
        $('#report_date').datepicker('destroy');
        $('#report_date').datepicker({
            dateFormat: 'yy-mm-dd',
            firstDay: 1,
            onSelect: function(dateText) {
                var date = new Date(dateText);
                var day = date.getDay();
                var diff = date.getDate() - day + (day == 0 ? -6 : 1);
                var monday = new Date(date.setDate(diff));
                var formatted = monday.getFullYear() + '-' + 
                               String(monday.getMonth() + 1).padStart(2, '0') + '-' + 
                               String(monday.getDate()).padStart(2, '0');
                $('#report_date').val(formatted);
            }
        });
    } else {
        $('#report_date').datepicker('destroy');
        $('#report_date').datepicker({
            dateFormat: 'yy-mm',
            changeMonth: true,
            changeYear: true,
            showButtonPanel: true,
            beforeShow: function(input, inst) {
                $("#ui-datepicker-div").addClass('month');
            },
            onClose: function(dateText, inst) {
                var month = $("#ui-datepicker-div .ui-datepicker-month :selected").val();
                var year = $("#ui-datepicker-div .ui-datepicker-year :selected").val();
                $(this).val(year + '-' + String(parseInt(month) + 1).padStart(2, '0'));
            }
        });
    }
}

function generateReport() {
    var type = $('#report_type').val();
    var dateStr = $('#report_date').val();
    
    if (!dateStr) {
        alert('请选择报告周期');
        return;
    }
    
    $('#report_content').html('<div style="text-align:center;padding:50px;color:#ccc;"><h3>正在生成报告...</h3></div>');
    
    var url;
    if (type === 'weekly') {
        url = "/api/v1/report/weekly/" + dateStr;
    } else {
        url = "/api/v1/report/monthly/" + dateStr;
    }
    
    $.get(url).done(function(data) {
        renderReport(data, type);
    }).fail(function() {
        $('#report_content').html('<div style="text-align:center;padding:50px;color:#ccc;"><h3>生成报告失败，请检查数据</h3></div>');
    });
}

function renderReport(data, type) {
    if (!data || Object.keys(data).length === 0) {
        $('#report_content').html('<div style="text-align:center;padding:50px;color:#ccc;"><h3>暂无报告数据</h3></div>');
        return;
    }
    
    var reportTitle = type === 'weekly' ? '周时间使用报告' : '月时间使用报告';
    var periodText = '';
    if (data.period) {
        periodText = data.period.start + ' 至 ' + data.period.end;
    }
    
    var html = '';
    
    html += '<div class="panel panel-default" style="background-color:transparent;border-color:#444;">';
    html += '<div class="panel-heading text-center" style="background-color:#1a4a6e;border-color:#444;">';
    html += '<h2 style="color:#fff;margin:10px 0;"><strong>' + reportTitle + '</strong></h2>';
    html += '<p style="color:#ccc;">' + periodText + '</p>';
    html += '<p style="color:#999;font-size:12px;">生成时间：' + (data.generated_at || new Date().toLocaleString()) + '</p>';
    html += '</div>';
    html += '<div class="panel-body" style="color:#ccc;">';
    
    if (data.summary && data.summary.key_insights && data.summary.key_insights.length > 0) {
        html += '<div style="margin-bottom:30px;">';
        html += '<h3 style="color:#91cc75;border-bottom:2px solid #91cc75;padding-bottom:10px;">关键洞察</h3>';
        html += '<div class="row">';
        for (var i = 0; i < data.summary.key_insights.length; i++) {
            var insight = data.summary.key_insights[i];
            var bgColor = insight.type === 'increase' ? 'rgba(145,204,117,0.2)' : 
                         insight.type === 'decrease' ? 'rgba(238,102,102,0.2)' : 
                         'rgba(84,112,198,0.2)';
            var borderColor = insight.type === 'increase' ? '#91cc75' : 
                             insight.type === 'decrease' ? '#ee6666' : '#5470c6';
            
            html += '<div class="col-md-6">';
            html += '<div style="background-color:' + bgColor + ';border-left:4px solid ' + borderColor + ';padding:15px;margin-bottom:15px;">';
            html += '<h4 style="color:' + borderColor + ';">' + insight.category + '</h4>';
            html += '<p style="margin:0;">' + insight.message + '</p>';
            html += '</div>';
            html += '</div>';
        }
        html += '</div>';
        html += '</div>';
    }
    
    html += '<div class="row" style="margin-bottom:30px;">';
    html += '<div class="col-md-6">';
    html += '<h3 style="color:#5470c6;border-bottom:2px solid #5470c6;padding-bottom:10px;">时间分布</h3>';
    html += '<div id="chart_time_dist" style="width:100%;height:350px;"></div>';
    html += '</div>';
    html += '<div class="col-md-6">';
    html += '<h3 style="color:#91cc75;border-bottom:2px solid #91cc75;padding-bottom:10px;">周期对比</h3>';
    html += '<div id="chart_compare" style="width:100%;height:350px;"></div>';
    html += '</div>';
    html += '</div>';
    
    if (data.trend_analysis && data.trend_analysis.periods) {
        html += '<div style="margin-bottom:30px;">';
        html += '<h3 style="color:#fac858;border-bottom:2px solid #fac858;padding-bottom:10px;">趋势变化</h3>';
        html += '<div id="chart_trend" style="width:100%;height:350px;"></div>';
        html += '</div>';
    }
    
    if (data.efficiency_analysis && Object.keys(data.efficiency_analysis).length > 0) {
        html += '<div style="margin-bottom:30px;">';
        html += '<h3 style="color:#73c0de;border-bottom:2px solid #73c0de;padding-bottom:10px;">效率分析</h3>';
        html += '<div class="row">';
        
        if (data.efficiency_analysis.average_efficiency_score !== undefined) {
            var scoreColor = data.efficiency_analysis.average_efficiency_score >= 80 ? '#91cc75' : 
                           data.efficiency_analysis.average_efficiency_score >= 60 ? '#fac858' : '#ee6666';
            var scoreText = data.efficiency_analysis.average_efficiency_score >= 80 ? '优秀' : 
                          data.efficiency_analysis.average_efficiency_score >= 60 ? '良好' : '需要提升';
            
            html += '<div class="col-md-4">';
            html += '<div style="text-align:center;padding:20px;background-color:rgba(0,0,0,0.3);border-radius:8px;">';
            html += '<p style="color:#ccc;">平均效率评分</p>';
            html += '<p style="font-size:48px;color:' + scoreColor + ';font-weight:bold;margin:10px 0;">' + 
                    data.efficiency_analysis.average_efficiency_score + '</p>';
            html += '<p style="color:' + scoreColor + ';">' + scoreText + '</p>';
            html += '</div>';
            html += '</div>';
        }
        
        if (data.efficiency_analysis.summary) {
            var summary = data.efficiency_analysis.summary;
            html += '<div class="col-md-4">';
            html += '<div style="padding:20px;background-color:rgba(0,0,0,0.3);border-radius:8px;height:100%;">';
            html += '<h4 style="color:#5470c6;margin-top:0;">时间构成</h4>';
            if (summary.focus) {
                html += '<p style="margin:8px 0;"><span style="display:inline-block;width:100px;">专注时间：</span>' + 
                        summary.focus.hours + ' 小时 (' + summary.focus.percent + '%)</p>';
            }
            if (summary.rest) {
                html += '<p style="margin:8px 0;"><span style="display:inline-block;width:100px;">休息时间：</span>' + 
                        summary.rest.hours + ' 小时 (' + summary.rest.percent + '%)</p>';
            }
            if (summary.other) {
                html += '<p style="margin:8px 0;"><span style="display:inline-block;width:100px;">其他时间：</span>' + 
                        summary.other.hours + ' 小时 (' + summary.other.percent + '%)</p>';
            }
            html += '</div>';
            html += '</div>';
        }
        
        if (data.efficiency_analysis.days_analyzed !== undefined) {
            html += '<div class="col-md-4">';
            html += '<div style="padding:20px;background-color:rgba(0,0,0,0.3);border-radius:8px;height:100%;">';
            html += '<h4 style="color:#91cc75;margin-top:0;">分析概况</h4>';
            html += '<p style="margin:8px 0;">分析天数：' + data.efficiency_analysis.days_analyzed + ' 天</p>';
            if (data.efficiency_analysis.summary && data.efficiency_analysis.summary.total_hours) {
                html += '<p style="margin:8px 0;">总记录时长：' + data.efficiency_analysis.summary.total_hours + ' 小时</p>';
            }
            html += '</div>';
            html += '</div>';
        }
        
        html += '</div>';
        html += '</div>';
    }
    
    if (data.summary && data.summary.conclusions && data.summary.conclusions.length > 0) {
        html += '<div>';
        html += '<h3 style="color:#3ba272;border-bottom:2px solid #3ba272;padding-bottom:10px;">总结与建议</h3>';
        
        for (var i = 0; i < data.summary.conclusions.length; i++) {
            var conclusion = data.summary.conclusions[i];
            var levelColor = conclusion.level === 'excellent' ? '#91cc75' : 
                            conclusion.level === 'good' ? '#5470c6' : 
                            conclusion.level === 'needs_improvement' ? '#ee6666' : 
                            conclusion.level === 'high' ? '#ee6666' : 
                            conclusion.level === 'medium' ? '#fac858' : '#91cc75';
            
            html += '<div style="background-color:rgba(0,0,0,0.2);border-left:4px solid ' + levelColor + ';padding:15px;margin-bottom:15px;">';
            html += '<h4 style="color:' + levelColor + ';margin-top:0;margin-bottom:8px;">' + conclusion.title + '</h4>';
            html += '<p style="margin:0;">' + conclusion.content + '</p>';
            html += '</div>';
        }
        
        html += '</div>';
    }
    
    html += '</div>';
    html += '</div>';
    
    $('#report_content').html(html);
    
    setTimeout(function() {
        renderReportCharts(data);
    }, 100);
}

function renderReportCharts(data) {
    if (data.time_distribution) {
        renderTimeDistChart(data.time_distribution);
    }
    
    if (data.week_comparison) {
        renderCompareChart(data.week_comparison);
    } else if (data.month_comparison) {
        renderCompareChart(data.month_comparison);
    }
    
    if (data.trend_analysis && data.trend_analysis.periods) {
        renderTrendChart(data.trend_analysis);
    }
}

function renderTimeDistChart(data) {
    var chart = echarts.init(document.getElementById('chart_time_dist'));
    
    var periods = [];
    var categories = {};
    var series = [];
    
    var colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452'];
    var colorIndex = 0;
    
    for (var period in data) {
        periods.push(period);
        var periodData = data[period];
        
        if (periodData.categories) {
            for (var cat in periodData.categories) {
                if (!categories[cat]) categories[cat] = [];
                categories[cat].push(periodData.categories[cat].hours);
            }
        } else {
            for (var cat in periodData) {
                if (!categories[cat]) categories[cat] = [];
                categories[cat].push(periodData[cat].hours);
            }
        }
    }
    
    for (var cat in categories) {
        while (categories[cat].length < periods.length) {
            categories[cat].push(0);
        }
        
        series.push({
            name: cat,
            type: 'bar',
            stack: 'total',
            emphasis: { focus: 'series' },
            itemStyle: { color: colors[colorIndex % colors.length] },
            data: categories[cat]
        });
        colorIndex++;
    }
    
    if (series.length === 0) {
        chart.setOption({
            title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#ccc' } }
        });
        return;
    }
    
    var option = {
        tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' }
        },
        legend: {
            data: Object.keys(categories),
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
            data: periods,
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

function renderCompareChart(data) {
    var chart = echarts.init(document.getElementById('chart_compare'));
    
    if (!data.summary) {
        chart.setOption({
            title: { text: '暂无对比数据', left: 'center', top: 'center', textStyle: { color: '#ccc' } }
        });
        return;
    }
    
    var categories = Object.keys(data.summary);
    var period1Data = [];
    var period2Data = [];
    
    for (var cat of categories) {
        var item = data.summary[cat];
        period1Data.push(item.period1_hours);
        period2Data.push(item.period2_hours);
    }
    
    var option = {
        tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' }
        },
        legend: {
            data: ['上期', '本期'],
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
            data: categories,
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
                name: '上期',
                type: 'bar',
                data: period1Data,
                itemStyle: { color: '#5470c6' }
            },
            {
                name: '本期',
                type: 'bar',
                data: period2Data,
                itemStyle: { color: '#91cc75' }
            }
        ]
    };
    
    chart.setOption(option);
}

function renderTrendChart(data) {
    var chart = echarts.init(document.getElementById('chart_trend'));
    
    var colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de'];
    var colorIndex = 0;
    
    var series = [];
    var categories = [];
    
    if (data.categories) {
        for (var cat in data.categories) {
            categories.push(cat);
            series.push({
                name: cat,
                type: 'line',
                smooth: true,
                symbol: 'circle',
                symbolSize: 6,
                lineStyle: { width: 2, color: colors[colorIndex % colors.length] },
                data: data.categories[cat].hours || []
            });
            colorIndex++;
        }
    }
    
    if (series.length === 0) {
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
            data: categories,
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

function printReport() {
    var reportContent = $('#report_content').html();
    
    if (reportContent.indexOf('正在生成报告') >= 0 || 
        reportContent.indexOf('暂无') >= 0) {
        alert('请先生成报告');
        return;
    }
    
    var printWindow = window.open('', '_blank');
    printWindow.document.write('<!DOCTYPE html><html><head><title>时间使用报告</title>');
    printWindow.document.write('<style>');
    printWindow.document.write('body { font-family: "Microsoft YaHei", Arial, sans-serif; padding: 40px; background-color: #fff; }');
    printWindow.document.write('.panel { border: 1px solid #ddd; border-radius: 4px; margin-bottom: 20px; }');
    printWindow.document.write('.panel-heading { background-color: #f5f5f5; padding: 15px; border-bottom: 1px solid #ddd; border-radius: 4px 4px 0 0; }');
    printWindow.document.write('.panel-body { padding: 15px; }');
    printWindow.document.write('h2, h3, h4 { margin-top: 0; }');
    printWindow.document.write('h2 { text-align: center; color: #333; }');
    printWindow.document.write('h3 { color: #5470c6; border-bottom: 2px solid #5470c6; padding-bottom: 10px; margin-top: 30px; }');
    printWindow.document.write('p { color: #666; line-height: 1.6; }');
    printWindow.document.write('.row { margin-right: -15px; margin-left: -15px; }');
    printWindow.document.write('.row::after { content: ""; display: table; clear: both; }');
    printWindow.document.write('.col-md-4, .col-md-6 { position: relative; min-height: 1px; padding-right: 15px; padding-left: 15px; float: left; }');
    printWindow.document.write('.col-md-4 { width: 33.33333333%; }');
    printWindow.document.write('.col-md-6 { width: 50%; }');
    printWindow.document.write('@media print { .col-md-4, .col-md-6 { float: left; } }');
    printWindow.document.write('</style>');
    printWindow.document.write('</head><body>');
    printWindow.document.write(reportContent.replace(/color:#ccc;/g, 'color:#666;')
                                        .replace(/color:#fff;/g, 'color:#333;')
                                        .replace(/background-color:#062a44;/g, 'background-color:#f9f9f9;')
                                        .replace(/background-color:#1a4a6e;/g, 'background-color:#e8e8e8;')
                                        .replace(/background-color:transparent;/g, '')
                                        .replace(/border-color:#444;/g, 'border-color:#ddd;'));
    printWindow.document.write('</body></html>');
    printWindow.document.close();
    printWindow.focus();
    printWindow.print();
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
    
    $('#report_type').change(updateDatePicker);
    $('#btn_generate').click(generateReport);
    $('#btn_export').click(printReport);
});
