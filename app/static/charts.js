const days = readPageData("daily-data")
const revenueByFormat = readPageData("format-data")

for (const container of document.querySelectorAll(".plot")) {
    drawDailyChart(container)
}

const donutContainer = document.querySelector(".ct-chart-traffic-share")
if (donutContainer) {
    drawRevenueDonut(donutContainer)
}

function readPageData(id) {
    return JSON.parse(document.getElementById(id).textContent)
}

function drawDailyChart(container) {
    const metric = container.dataset.metric
    const kind = container.dataset.kind

    const data = {
        labels: days.map((day) => day.day.slice(5)),
        series: [days.map((day) => makePoint(day, metric))]
    }
    const options = {
        low: 0,
        showArea: kind === "main",
        fullWidth: true,
        chartPadding: {left: 15, top: 15, right: 40, bottom: 0},
        axisX: {
            showGrid: false,
            labelInterpolationFnc: makeLabelFilter(container)
        },
        axisY: {showGrid: false, showLabel: false, offset: 0},
        plugins: [Chartist.plugins.tooltip()]
    }

    if (kind === "bar") {
        const chart = new Chartist.Bar(container, data, options)
        fitBarWidth(chart, container)
    } else {
        new Chartist.Line(container, data, options)
    }
}

function makePoint(day, metric) {
    const value = day[metric]
    if (value === null || value === undefined) {
        return null
    }
    return {
        meta: day.day,
        value: Number(value.toFixed(5))
    }
}

function makeLabelFilter(container) {
    const isNarrow = container.clientWidth < 480
    const maxLabels = isNarrow ? 4 : 8
    const step = Math.ceil(days.length / maxLabels)
    return function (label, index) {
        return index % step === 0 ? label : null
    }
}

function fitBarWidth(chart, container) {
    chart.on("draw", function (item) {
        if (item.type === "bar") {
            const width = Math.min(20, container.clientWidth / days.length * 0.6)
            item.element.attr({style: "stroke-width:" + width + "px"})
        }
    })
}

function drawRevenueDonut(container) {
    const chart = new Chartist.Pie(container, {series: Object.values(revenueByFormat)}, {
        donut: true,
        donutWidth: 22,
        showLabel: false,
        plugins: [Chartist.plugins.tooltip()]
    })
    chart.on("created", function () {
        const legendKeys = document.querySelectorAll(".legend-key")
        const slices = container.querySelectorAll(".ct-slice-donut")
        slices.forEach(function (slice, index) {
            legendKeys[index].style.backgroundColor = getComputedStyle(slice).stroke
        })
    })
}
