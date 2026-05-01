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
    var lastMonth = new Date(today.getFullYear(), today.getMonth() - 1, today.getDate());
    
    var startDefault = lastMonth.getFullYear() + '-' + 
                      String(lastMonth.getMonth() + 1).padStart(2, '0') + '-' + 
                      String(lastMonth.getDate()).padStart(2, '0');
    
    $('#start_date').val(startDefault);
    $('#end_date').val(date_now);
    $('#compare1_start').val(startDefault);
    $('#compare1_end').val(date_now);
    
    var twoMonthsAgo = new Date(today.getFullYear(), today.getMonth() - 2, today.getDate());
    var twoMonthsStart = twoMonthsAgo.getFullYear() + '-' + 
                        String(twoMonthsAgo.getMonth() + 1).padStart(2, '0') + '-' + 
                        String(twoMonthsAgo.getDate()).padStart(2, '0');
    var lastMonthEnd = new Date(today.getFullYear(), today.getMonth(), 0);
    var lastMonthEndStr = lastMonthEnd.getFullYear() + '-' + 
                         String(lastMonthEnd.getMonth() + 1).padStart(2, '0') + '-' + 
                         String(lastMonthEnd.getDate()).padStart(2, '0');
    $('#compare2_start').val(twoMonthsStart);
    $('#compare2_end').val(lastMonthEndStr);
    
    $('#start_date').datepicker({dateFormat: 'yy-mm-dd'});
    $('#end_date').datepicker({dateFormat: 'yy-mm-dd'});
    $('#compare1_start').datepicker({dateFormat: 'yy-mm-dd'});
    $('#compare1_end').datepicker({dateFormat: 'yy-mm-dd'});
    $('#compare2_start').datepicker({dateFormat: 'yy-mm-dd'});
    $('#compare2_end').datepicker({dateFormat: 'yy-mm-dd'});
}

function queryData() {
    var freq = $('#freq_select').val();
    var startDate = $('#start_date').val();
    var endDate = $('#end_date').val();
    
    if (!startDate || !endDate) {
        alert('请选择开始日期和结束日期');
        return;
    }
    
    var url = "/api/v1/analysis/multi-dimension/" + freq + "/" + startDate + "/" + endDate;
    
    $.get(url).done(function(data) {
        renderDistributionChart(data, freq);
        renderPieChart(data);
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
    
    var periods = [];
    var categories = {};
    var seriesData = [];
    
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
    
    var colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4'];
    var colorIndex = 0;
    
    for (var cat in categories) {
        while (categories[cat].length < periods.length) {
            categories[cat].push(0);
        }
        
        seriesData.push({
            name: cat,
            type: 'bar',
            stack: 'total',
            emphasis: { focus: 'series' },
            data: categories[cat],
            itemStyle: { color: colors[colorIndex % colors.length] }
        });
        colorIndex++;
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
        series: seriesData
    };
    
    chart.setOption(option);
}

function renderPieChart(data) {
    var chart = echarts.init(document.getElementById('chart_pie'));
    
    var categoryTotals = {};
    
    for (var period in data) {
        var periodData = data[period];
        
        if (periodData.categories) {
            for (var cat in periodData.categories) {
                if (!categoryTotals[cat]) categoryTotals[cat] = 0;
                categoryTotals[cat] += periodData.categories[cat].hours;
            }
        } else {
            for (var cat in periodData) {
                if (!categoryTotals[cat]) categoryTotals[cat] = 0;
                categoryTotals[cat] += periodData[cat].hours;
            }
        }
    }
    
    var pieData = [];
    for (var cat in categoryTotals) {
        pieData.push({
            name: cat,
            value: Math.round(categoryTotals[cat] * 100) / 100
        });
    }
    
    if (pieData.length === 0) {
        pieData = [{ name: '暂无数据', value: 1 }];
    }
    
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
        series: [
            {
                name: '时间分布',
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
            }
        ]
    };
    
    chart.setOption(option);
}

function renderCompareChart(data) {
    var chart = echarts.init(document.getElementById('chart_compare'));
    
    var summary = data.summary || {};
    var categories = Object.keys(summary);
    
    var period1Data = [];
    var period2Data = [];
    
    for (var cat of categories) {
        var item = summary[cat];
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
    var categories = Object.keys(summary);
    
    if (categories.length === 0) {
        tbody.append('<tr><td colspan="5" style="text-align:center;color:#ccc;">暂无对比数据</td></tr>');
        return;
    }
    
    for (var cat of categories) {
        var item = summary[cat];
        var changeClass = item.change_percent > 0 ? 'text-success' : item.change_percent < 0 ? 'text-danger' : '';
        var changeSign = item.change_percent > 0 ? '+' : '';
        
        var row = $('<tr></tr>');
        row.append('<td>' + cat + '</td>');
        row.append('<td>' + item.period1_minutes + '</td>');
        row.append('<td>' + item.period2_minutes + '</td>');
        row.append('<td class="' + changeClass + '">' + changeSign + item.change_minutes + '</td>');
        row.append('<td class="' + changeClass + '">' + changeSign + item.change_percent + '%</td>');
        tbody.append(row);
    }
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
    
    $('#btn_query').click(queryData);
    $('#btn_compare').click(compareData);
    
    queryData();
});
