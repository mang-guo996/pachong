/**
 * ECharts 图表配置
 * 统一主题、颜色方案和图表初始化
 */

// 全局颜色方案
const gradientColors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe', '#43e97b', '#fa709a', '#fee140', '#a18cd1'];

// 全局 ECharts 主题配置
const chartTheme = {
    backgroundColor: 'transparent',
    textStyle: { color: '#e2e8f0', fontFamily: "'Inter', sans-serif" },
};

/**
 * 加载热门专业 TOP10 柱状图
 */
function loadTopMajorsChart() {
    fetch('/api/top_majors?n=10')
        .then(r => r.json())
        .then(data => {
            const chart = echarts.init(document.getElementById('chart-top-majors'), chartTheme);
            chart.setOption({
                tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
                grid: { left: '20%', right: '10%', bottom: '5%', top: '5%' },
                xAxis: {
                    type: 'value',
                    axisLabel: { color: '#94a3b8' },
                    splitLine: { lineStyle: { color: '#1e293b' } },
                },
                yAxis: {
                    type: 'category',
                    data: data.names.slice().reverse(),
                    axisLabel: { color: '#e2e8f0', fontSize: 13 },
                    axisLine: { lineStyle: { color: '#334155' } },
                },
                series: [{
                    type: 'bar',
                    data: data.scores.slice().reverse(),
                    itemStyle: {
                        color: function (params) {
                            const len = data.scores.length;
                            const idx = params.dataIndex;
                            return new echarts.graphic.LinearGradient(0, 0, 1, 0, [
                                { offset: 0, color: idx >= len - 3 ? '#f5576c' : '#667eea' },
                                { offset: 1, color: idx >= len - 3 ? '#ff6b9d' : '#764ba2' },
                            ]);
                        },
                        borderRadius: [0, 6, 6, 0],
                    },
                    barWidth: '55%',
                    label: {
                        show: true,
                        position: 'right',
                        color: '#e2e8f0',
                        fontWeight: 'bold',
                        formatter: '{c}',
                    },
                    animationDelay: function (idx) { return idx * 80; },
                }],
                animationEasing: 'elasticOut',
            });
            window.addEventListener('resize', () => chart.resize());
        });
}

/**
 * 加载年度热度趋势图
 */
function loadYearTrendChart() {
    fetch('/api/year_comparison')
        .then(r => r.json())
        .then(data => {
            const chart = echarts.init(document.getElementById('chart-year-trend'), chartTheme);
            chart.setOption({
                tooltip: { trigger: 'axis' },
                legend: {
                    data: ['平均热度', '最高热度', '最低热度'],
                    textStyle: { color: '#94a3b8' },
                    top: 0,
                },
                grid: { top: '15%', bottom: '10%', left: '8%', right: '5%' },
                xAxis: {
                    type: 'category',
                    data: data.years,
                    axisLabel: { color: '#94a3b8' },
                    axisLine: { lineStyle: { color: '#334155' } },
                },
                yAxis: {
                    type: 'value',
                    axisLabel: { color: '#94a3b8' },
                    splitLine: { lineStyle: { color: '#1e293b' } },
                },
                series: [
                    {
                        name: '平均热度',
                        type: 'line',
                        data: data.avg_heat,
                        smooth: true,
                        lineStyle: { width: 3, color: '#667eea' },
                        areaStyle: {
                            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                                { offset: 0, color: 'rgba(102,126,234,0.3)' },
                                { offset: 1, color: 'rgba(102,126,234,0)' },
                            ]),
                        },
                        itemStyle: { color: '#667eea' },
                    },
                    {
                        name: '最高热度',
                        type: 'line',
                        data: data.max_heat,
                        smooth: true,
                        lineStyle: { width: 2, type: 'dashed', color: '#f5576c' },
                        itemStyle: { color: '#f5576c' },
                    },
                    {
                        name: '最低热度',
                        type: 'line',
                        data: data.min_heat,
                        smooth: true,
                        lineStyle: { width: 2, type: 'dashed', color: '#43e97b' },
                        itemStyle: { color: '#43e97b' },
                    },
                ],
            });
            window.addEventListener('resize', () => chart.resize());
        });
}

/**
 * 加载学科门类分布饼图
 */
function loadDisciplineChart() {
    fetch('/api/discipline_stats')
        .then(r => r.json())
        .then(data => {
            const chart = echarts.init(document.getElementById('chart-discipline'), chartTheme);
            const pieData = data.disciplines.map((d, i) => ({
                name: d,
                value: data.avg_heat[i],
            }));

            chart.setOption({
                tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
                series: [{
                    type: 'pie',
                    radius: ['35%', '70%'],
                    center: ['50%', '55%'],
                    data: pieData,
                    itemStyle: {
                        borderColor: '#0f172a',
                        borderWidth: 2,
                        borderRadius: 6,
                        color: function (params) {
                            return gradientColors[params.dataIndex % gradientColors.length];
                        },
                    },
                    label: { color: '#e2e8f0', fontSize: 11 },
                    emphasis: {
                        itemStyle: {
                            shadowBlur: 20,
                            shadowColor: 'rgba(0,0,0,0.5)',
                        },
                    },
                }],
            });
            window.addEventListener('resize', () => chart.resize());
        });
}

/**
 * 加载录取分数分布柱状图
 */
function loadScoreDistChart() {
    fetch('/api/score_distribution')
        .then(r => r.json())
        .then(data => {
            const chart = echarts.init(document.getElementById('chart-score-dist'), chartTheme);
            chart.setOption({
                tooltip: { trigger: 'axis' },
                grid: { bottom: '18%', left: '12%' },
                xAxis: {
                    type: 'category',
                    data: data.ranges,
                    axisLabel: { color: '#94a3b8', rotate: 30 },
                    axisLine: { lineStyle: { color: '#334155' } },
                },
                yAxis: {
                    type: 'value',
                    name: '记录数',
                    axisLabel: { color: '#94a3b8' },
                    splitLine: { lineStyle: { color: '#1e293b' } },
                },
                series: [{
                    type: 'bar',
                    data: data.counts,
                    itemStyle: {
                        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                            { offset: 0, color: '#4facfe' },
                            { offset: 1, color: '#00f2fe' },
                        ]),
                        borderRadius: [4, 4, 0, 0],
                    },
                    animationDelay: function (idx) { return idx * 100; },
                }],
            });
            window.addEventListener('resize', () => chart.resize());
        });
}
