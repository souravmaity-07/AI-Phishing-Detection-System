/**
 * Chart.js — pie, bar, and line charts for security dashboard
 */
(function () {
    const dataEl = document.getElementById("chartData");
    if (!dataEl || typeof Chart === "undefined") return;

    let chartData;
    try {
        chartData = JSON.parse(dataEl.textContent);
    } catch (e) {
        return;
    }

    const gridColor = "rgba(148, 163, 184, 0.15)";
    const textColor = "#94a3b8";
    const cyan = "#00d4ff";
    const red = "#ef4444";
    const green = "#10b981";
    const purple = "#7c3aed";

    const defaultOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                labels: { color: textColor, font: { size: 11 } },
            },
        },
        scales: {
            x: {
                ticks: { color: textColor },
                grid: { color: gridColor },
            },
            y: {
                ticks: { color: textColor },
                grid: { color: gridColor },
                beginAtZero: true,
            },
        },
    };

    let pieChart, barChart, lineChart;

    const pieCtx = document.getElementById("pieChart");
    if (pieCtx) {
        pieChart = new Chart(pieCtx, {
            type: "doughnut",
            data: {
                labels: chartData.pie.labels,
                datasets: [{
                    data: chartData.pie.values,
                    backgroundColor: [green, red],
                    borderColor: ["#0a0e17", "#0a0e17"],
                    borderWidth: 2,
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: "bottom", labels: { color: textColor } },
                },
            },
        });
    }

    const barCtx = document.getElementById("barChart");
    if (barCtx) {
        barChart = new Chart(barCtx, {
            type: "bar",
            data: {
                labels: chartData.bar.labels,
                datasets: [{
                    label: "Risk %",
                    data: chartData.bar.values,
                    backgroundColor: chartData.bar.values.map((v) =>
                        v >= 70 ? red : v >= 40 ? "#f59e0b" : green
                    ),
                    borderRadius: 6,
                }],
            },
            options: {
                ...defaultOptions,
                plugins: { legend: { display: false } },
            },
        });
    }

    const lineCtx = document.getElementById("lineChart");
    if (lineCtx) {
        lineChart = new Chart(lineCtx, {
            type: "line",
            data: {
                labels: chartData.line.labels,
                datasets: [{
                    label: "Scans",
                    data: chartData.line.values,
                    borderColor: cyan,
                    backgroundColor: "rgba(0, 212, 255, 0.1)",
                    fill: true,
                    tension: 0.4,
                    pointBackgroundColor: cyan,
                }],
            },
            options: {
                ...defaultOptions,
                plugins: { legend: { display: false } },
            },
        });
    }

    // Optional: reload page to refresh charts after new scan (simple approach)
    window.refreshDashboardCharts = function () {
        setTimeout(() => location.reload(), 1500);
    };
})();
