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
    var today = new Date();
    var lastMonth = new Date(today.getFullYear(), today.getMonth() - 1, today.getDate());
    
    var startDefault = lastMonth.getFullYear() + '-' + 
                      String(lastMonth.getMonth() + 1).padStart(2, '0') + '-' + 
                      String(lastMonth.getDate()).padStart(2, '0');
    
    $('#start_date').val(startDefault);
    $('#end_date').val(date_now);
    
    var twoMonthsAgo = new Date(today.getFullYear(), today.getMonth() - 2, today.getDate());
    var twoMonthsStart = twoMonthsAgo.getFullYear() + '-' + 
                        String(twoMonthsAgo.getMonth() + 1).padStart(2, '0') + '-' + 
                        String(twoMonthsAgo.getDate()).padStart(2, '0');
    var lastMonthEnd = new Date(today.getFullYear(), today.getMonth(), 0);
    var lastMonthEndStr = lastMonthEnd.getFullYear() + '-' + 
                         String(lastMonthEnd.getMonth() + 1).padStart(2, '0') + '-' + 
                         String(lastMonthEnd.getDate()).padStart(2, '0');
    
    var compare1Start = addDays(date_now, -14);
    var compare1End = addDays(date_now, -8);
    var compare2Start = addDays(date_now, -7);
    var compare2End = date_now;
    
    $('#compare1_start').val(compare1Start);
    $('#compare1_end').val(compare1End);
    $('#compare2_start').val(compare2Start);
    $('#compare2_end').val(compare2End);
    
    $('#id_start').text(startDefault);
    $('#id_end').text(date_now);
    
    $('#start_date').datepicker({dateFormat: 'yy-mm-dd'});
    $('#end_date').datepicker({dateFormat: 'yy-mm-dd'});
    $('#compare1_start').datepicker({dateFormat: 'yy-mm-dd'});
    $('#compare1_end').datepicker({dateFormat: 'yy-mm-dd'});
    $('#compare2_start').datepicker({dateFormat: 'yy-mm-dd'});
    $('#compare2_end').datepicker({dateFormat: 'yy-mm-dd'});
}

function clearCharts() {
    var charts = ["chart_distribution", "chart_pie", "chart_compare"];
    for (var i = 0; i < charts.length; i++) {
        var chart = echarts.init(document.getElementById(charts[i]));
        chart.clear();
    }
    $('#table_details').html('');
    $('#compare_table').html('');
}

function queryData() {
    var freq = $('#freq_select').val();
    var startDate = $('#start_date').val();
    var endDate = $('#end_date').val();
    
    if (!startDate || !endDate) {
        alert('请选择开始日期和结束日期');
        return;
    }
    
    $('#id_freq').text(freq === 'day' ? '按天' : freq === 'week' ? '按周' : '按月');
    $('#id_start').text(startDate);
    $('#id_end').text(endDate);
    
    var freqText = '按天';
    if (freq === 'week') freqText = '按周';
    else if (freq === 'month') freqText = '按月';
    else if (freq === 'year') freqText = '按年';
    $('#id_freq').text(freqText);
    
    clearCharts();
    
    var url = "/api/v1/analysis/multi-dimension/" + freq + "/" + startDate + "/" + endDate;
    
    $.get(url).done(function(data) {
        renderDistributionChart(data, freq);
        renderPieChart(data);
        renderDetailTable(data);
    });
}

function compareData() {
    var freq = $('#freq_select').val();
    var p1_start = $('#compare1_start').val();
    var p1_end = $('#compare1_end').val();
    var p2_start = $('#compare2_start').val();
    var p2_end = $('#compare2_end').val();
    
    if (!p1_start || !p1_end || !p2_start || !p2_end) {
        alert('请选择完整的对比周期');
        return;
    }
    
    var url = "/api/v1/analysis/compare?period1_start=" + p1_start + 
              "&period1_end=" + p1_end + 
              "&period2_start=" + p2_start + 
              "&period2_end=" + p2_end + 
              "&freq=" + freq;
    
    $.get(url).done(function(data) {
        renderCompareChart(data);
        renderCompareTable(data);
    });
}

function renderDistributionChart(data, freq) {
    var chart = echarts.init(document.getElementById('chart_distribution'));
    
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
    
    var seriesData = [];
    var colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4'];
    
    for (var i = 0; i < categories.length; i++) {
        var cat = categories[i];
        var values = [];
        if (chartData[cat]) {
            for (var j = 0; j < chartData[cat].length; j++) {
                values.push(chartData[cat][j].hours);
            }
        }
        seriesData.push({
            name: cat,
            type: 'bar',
            stack: 'total',
            emphasis: { focus: 'series' },
            data: values,
            itemStyle: { color: colors[i % colors.length] }
        });
    }
    
    var option = {
        tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' },
            formatter: function(params) {
                var result = params[0].axisValue + '<br/>';
                for (var i = 0; i < params.length; i++) {
                    if (params[i].data > 0) {
                        result += params[i].marker + params[i].seriesName + ': ' + params[i].data + ' 小时<br/>';
                    }
                }
                return result;
            }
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
        series: seriesData
    };
    
    chart.setOption(option);
}

function renderPieChart(data) {
    var chart = echarts.init(document.getElementById('chart_pie'));
    
    var total = data.total || {};
    var categories = data.categories || [];
    
    var pieData = [];
    for (var i = 0; i < categories.length; i++) {
        var cat = categories[i];
        if (total[cat]) {
            pieData.push({
                name: cat,
                value: total[cat].hours
            });
        }
    }
    
    if (pieData.length === 0) {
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
    
    var option = {
        tooltip: {
            trigger: 'item',
            formatter: '{a} <br/>{b}: {c} 小时 ({d}%)'
        },
        legend: {
            orient: 'vertical',
            left: 'left',
            textStyle: { color: '#ccc' }
        },
        color: colors,
        series: [
            {
                name: '时间分布',
                type: 'pie',
                radius: ['40%', '70%'],
                center: ['55%', '50%'],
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
            }
        ]
    };
    
    chart.setOption(option);
}

function renderDetailTable(data) {
    var tbody = $('#table_details');
    tbody.empty();
    
    var total = data.total || {};
    var categories = data.categories || [];
    
    if (categories.length === 0) {
        tbody.append('<tr><td colspan="4" style="text-align:center;color:#ccc;">暂无数据</td></tr>');
        return;
    }
    
    for (var i = 0; i < categories.length; i++) {
        var cat = categories[i];
        var item = total[cat] || { minutes: 0, hours: 0, count: 0 };
        var row = $('<tr></tr>');
        row.append('<td>' + cat + '</td>');
        row.append('<td>' + item.minutes + '</td>');
        row.append('<td>' + item.hours + '</td>');
        row.append('<td>' + item.count + '</td>');
        tbody.append(row);
    }
}

function renderCompareChart(data) {
    var chart = echarts.init(document.getElementById('chart_compare'));
    
    var summary = data.summary || {};
    var categories = data.categories || [];
    
    if (categories.length === 0) {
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
    
    var period1Data = [];
    var period2Data = [];
    
    for (var i = 0; i < categories.length; i++) {
        var cat = categories[i];
        var item = summary[cat] || { period1_hours: 0, period2_hours: 0 };
        period1Data.push(item.period1_hours);
        period2Data.push(item.period2_hours);
    }
    
    var option = {
        tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' }
        },
        legend: {
            data: ['周期1', '周期2'],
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
                name: '周期1',
                type: 'bar',
                data: period1Data,
                itemStyle: { color: '#5470c6' }
            },
            {
                name: '周期2',
                type: 'bar',
                data: period2Data,
                itemStyle: { color: '#91cc75' }
            }
        ]
    };
    
    chart.setOption(option);
}

function renderCompareTable(data) {
    var tbody = $('#compare_table');
    tbody.empty();
    
    var summary = data.summary || {};
    var categories = data.categories || [];
    
    if (categories.length === 0) {
        tbody.append('<tr><td colspan="5" style="text-align:center;color:#ccc;">暂无对比数据</td></tr>');
        return;
    }
    
    for (var i = 0; i < categories.length; i++) {
        var cat = categories[i];
        var item = summary[cat] || { 
            period1_hours: 0, 
            period2_hours: 0, 
            change_minutes: 0, 
            change_percent: 0 
        };
        
        var changeClass = item.change_percent > 0 ? 'text-success' : item.change_percent < 0 ? 'text-danger' : '';
        var changeSign = item.change_percent > 0 ? '+' : '';
        
        var row = $('<tr></tr>');
        row.append('<td>' + cat + '</td>');
        row.append('<td>' + item.period1_hours + '</td>');
        row.append('<td>' + item.period2_hours + '</td>');
        row.append('<td class="' + changeClass + '">' + changeSign + item.change_minutes + '</td>');
        row.append('<td class="' + changeClass + '">' + changeSign + item.change_percent + '%</td>');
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
        var today = new Date();
        var startDate = null;
        
        if (freq === 'day') {
            startDate = addDays(date_now, -7);
        } else if (freq === 'week') {
            startDate = addDays(date_now, -28);
        } else if (freq === 'month') {
            startDate = addDays(date_now, -90);
        } else {
            startDate = addDays(date_now, -365);
        }
        
        $('#start_date').val(startDate);
        $('#end_date').val(date_now);
        $('#id_start').text(startDate);
        $('#id_end').text(date_now);
    });
    
    $('#btn_query').click(queryData);
    $('#btn_compare').click(compareData);
    
    queryData();
});
