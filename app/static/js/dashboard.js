const moneyFormatter = new Intl.NumberFormat("es-BO", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 2,
});

const numberFormatter = new Intl.NumberFormat("es-BO");

const palette = {
    ink: "#20242a",
    blue: "#9fc9dc",
    blueStrong: "#467f99",
    orange: "#f2a66b",
    orangeStrong: "#c66d32",
    sage: "#8eaa9a",
    cream: "#fff4dc",
    grey: "#d8ddd8",
};

const chartColors = [
    palette.blue,
    palette.orange,
    palette.sage,
    "#d7bf8f",
    "#7f9fb1",
    "#e6c2a4",
    "#b7c7ad",
    "#d3d5db",
    "#f1d890",
    "#a8b8cc",
];

function getCanvas(id) {
    const canvas = document.getElementById(id);
    if (!canvas || typeof Chart === "undefined") {
        return null;
    }
    return canvas;
}

function baseChartOptions(extra = {}) {
    return {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                labels: {
                    boxWidth: 12,
                    boxHeight: 12,
                    color: palette.ink,
                    font: { weight: "700" },
                },
            },
            tooltip: {
                backgroundColor: "#20242a",
                padding: 12,
                cornerRadius: 8,
                titleFont: { weight: "800" },
                bodyFont: { weight: "700" },
            },
        },
        scales: {
            x: {
                grid: { display: false },
                ticks: { color: "#717781", font: { weight: "700" } },
            },
            y: {
                beginAtZero: true,
                grid: { color: "rgba(32, 36, 42, 0.08)" },
                ticks: { color: "#717781", font: { weight: "700" } },
            },
        },
        ...extra,
    };
}

function createCharts(payload) {
    if (!payload || !payload.charts) {
        return;
    }

    const charts = payload.charts;
    const trendCanvas = getCanvas("revenueTrendChart");
    if (trendCanvas) {
        new Chart(trendCanvas, {
            type: "line",
            data: {
                labels: charts.revenue_trend.labels,
                datasets: [{
                    label: "Ingresos",
                    data: charts.revenue_trend.values,
                    borderColor: palette.blueStrong,
                    backgroundColor: "rgba(159, 201, 220, 0.22)",
                    fill: true,
                    tension: 0.38,
                    pointRadius: 3,
                    pointHoverRadius: 6,
                }],
            },
            options: baseChartOptions({
                plugins: {
                    ...baseChartOptions().plugins,
                    legend: { display: false },
                    tooltip: {
                        ...baseChartOptions().plugins.tooltip,
                        callbacks: {
                            label: (context) => moneyFormatter.format(context.parsed.y || 0),
                        },
                    },
                },
                scales: {
                    x: baseChartOptions().scales.x,
                    y: {
                        ...baseChartOptions().scales.y,
                        ticks: {
                            ...baseChartOptions().scales.y.ticks,
                            callback: (value) => moneyFormatter.format(value),
                        },
                    },
                },
            }),
        });
    }

    const categoryCanvas = getCanvas("revenueByCategoryChart");
    if (categoryCanvas) {
        new Chart(categoryCanvas, {
            type: "bar",
            data: {
                labels: charts.revenue_by_category.labels,
                datasets: [{
                    label: "Ingresos",
                    data: charts.revenue_by_category.values,
                    backgroundColor: chartColors,
                    borderRadius: 8,
                }],
            },
            options: baseChartOptions({
                plugins: {
                    ...baseChartOptions().plugins,
                    legend: { display: false },
                },
            }),
        });
    }

    const branchCanvas = getCanvas("revenueByBranchChart");
    if (branchCanvas) {
        new Chart(branchCanvas, {
            type: "bar",
            data: {
                labels: charts.revenue_by_branch.labels,
                datasets: [{
                    label: "Ingresos",
                    data: charts.revenue_by_branch.values,
                    backgroundColor: [palette.ink, palette.blue, palette.orange, palette.sage, "#d7bf8f"],
                    borderRadius: 8,
                }],
            },
            options: baseChartOptions({
                indexAxis: "y",
                plugins: {
                    ...baseChartOptions().plugins,
                    legend: { display: false },
                },
            }),
        });
    }

    const paymentCanvas = getCanvas("paymentMethodsChart");
    if (paymentCanvas) {
        new Chart(paymentCanvas, {
            type: "doughnut",
            data: {
                labels: charts.payment_methods.labels,
                datasets: [{
                    data: charts.payment_methods.values,
                    backgroundColor: chartColors,
                    borderColor: "#fffdfa",
                    borderWidth: 4,
                }],
            },
            options: baseChartOptions({
                cutout: "66%",
                scales: {},
            }),
        });
    }

    const productCanvas = getCanvas("topProductsChart");
    if (productCanvas) {
        new Chart(productCanvas, {
            type: "bar",
            data: {
                labels: charts.top_products.labels,
                datasets: [{
                    label: "Ingresos",
                    data: charts.top_products.values,
                    backgroundColor: palette.orange,
                    borderRadius: 8,
                }],
            },
            options: baseChartOptions({
                indexAxis: "y",
                plugins: {
                    ...baseChartOptions().plugins,
                    legend: { display: false },
                },
            }),
        });
    }

    const distributionCanvas = getCanvas("categoryDistributionChart");
    if (distributionCanvas) {
        new Chart(distributionCanvas, {
            type: "polarArea",
            data: {
                labels: charts.category_distribution.labels,
                datasets: [{
                    data: charts.category_distribution.values,
                    backgroundColor: chartColors.map((color) => `${color}cc`),
                    borderColor: "#fffdfa",
                    borderWidth: 3,
                }],
            },
            options: baseChartOptions({
                scales: {
                    r: {
                        grid: { color: "rgba(32, 36, 42, 0.08)" },
                        ticks: { display: false },
                    },
                },
            }),
        });
    }
}

function initSalesTable(rows) {
    const body = document.querySelector("[data-sales-body]");
    if (!body) {
        return;
    }

    const searchInput = document.getElementById("salesSearch");
    const rowsPerPage = document.getElementById("rowsPerPage");
    const prevPage = document.getElementById("prevPage");
    const nextPage = document.getElementById("nextPage");
    const pageIndicator = document.getElementById("pageIndicator");
    const tableSummary = document.getElementById("tableSummary");
    const sortableHeaders = document.querySelectorAll("[data-sort]");

    const state = {
        rows: Array.isArray(rows) ? rows : [],
        query: "",
        page: 1,
        perPage: Number(rowsPerPage?.value || 10),
        sortKey: "sale_date",
        sortDirection: "desc",
    };

    function escapeHtml(value) {
        return String(value)
            .replaceAll("&", "&amp;")
            .replaceAll("<", "&lt;")
            .replaceAll(">", "&gt;")
            .replaceAll('"', "&quot;")
            .replaceAll("'", "&#039;");
    }

    function rowMatches(row) {
        const query = state.query.trim().toLowerCase();
        if (!query) {
            return true;
        }

        return Object.values(row).some((value) =>
            String(value).toLowerCase().includes(query)
        );
    }

    function compareRows(a, b) {
        const key = state.sortKey;
        const direction = state.sortDirection === "asc" ? 1 : -1;
        const numericKeys = ["id", "quantity", "unit_price", "total_sale"];
        let first = a[key];
        let second = b[key];

        if (numericKeys.includes(key)) {
            first = Number(first);
            second = Number(second);
        } else {
            first = String(first).toLowerCase();
            second = String(second).toLowerCase();
        }

        if (first > second) {
            return direction;
        }
        if (first < second) {
            return -direction;
        }
        return 0;
    }

    function getVisibleRows() {
        return state.rows.filter(rowMatches).sort(compareRows);
    }

    function renderTable() {
        const visibleRows = getVisibleRows();
        const totalPages = Math.max(1, Math.ceil(visibleRows.length / state.perPage));
        state.page = Math.min(state.page, totalPages);

        const start = (state.page - 1) * state.perPage;
        const pageRows = visibleRows.slice(start, start + state.perPage);

        if (pageRows.length === 0) {
            body.innerHTML = `
                <tr>
                    <td colspan="8" class="text-center py-4">No se encontraron registros.</td>
                </tr>
            `;
        } else {
            body.innerHTML = pageRows.map((row) => `
                <tr>
                    <td>${escapeHtml(row.sale_date)}</td>
                    <td>${escapeHtml(row.product)}</td>
                    <td><span class="tag">${escapeHtml(row.category)}</span></td>
                    <td>${numberFormatter.format(row.quantity)}</td>
                    <td>${moneyFormatter.format(row.unit_price)}</td>
                    <td><strong>${moneyFormatter.format(row.total_sale)}</strong></td>
                    <td>${escapeHtml(row.payment_method)}</td>
                    <td>${escapeHtml(row.branch)}</td>
                </tr>
            `).join("");
        }

        tableSummary.textContent = `${numberFormatter.format(visibleRows.length)} registros`;
        pageIndicator.textContent = `Página ${state.page} de ${totalPages}`;
        prevPage.disabled = state.page <= 1;
        nextPage.disabled = state.page >= totalPages;
    }

    searchInput?.addEventListener("input", (event) => {
        state.query = event.target.value;
        state.page = 1;
        renderTable();
    });

    rowsPerPage?.addEventListener("change", (event) => {
        state.perPage = Number(event.target.value);
        state.page = 1;
        renderTable();
    });

    prevPage?.addEventListener("click", () => {
        state.page -= 1;
        renderTable();
    });

    nextPage?.addEventListener("click", () => {
        state.page += 1;
        renderTable();
    });

    sortableHeaders.forEach((header) => {
        header.addEventListener("click", () => {
            const key = header.dataset.sort;
            if (state.sortKey === key) {
                state.sortDirection = state.sortDirection === "asc" ? "desc" : "asc";
            } else {
                state.sortKey = key;
                state.sortDirection = "asc";
            }
            state.page = 1;
            renderTable();
        });
    });

    renderTable();
}

function initTooltips() {
    if (typeof bootstrap === "undefined") {
        return;
    }

    document.querySelectorAll("[data-bs-toggle='tooltip']").forEach((element) => {
        new bootstrap.Tooltip(element);
    });
}

function initDeleteConfirmations() {
    document.querySelectorAll("[data-confirm-delete]").forEach((button) => {
        button.addEventListener("click", (event) => {
            const confirmed = window.confirm("¿Eliminar este registro de venta?");
            if (!confirmed) {
                event.preventDefault();
            }
        });
    });
}

document.addEventListener("DOMContentLoaded", () => {
    const payload = window.dashboardPayload || {};
    createCharts(payload);
    initSalesTable(payload.sales_rows || []);
    initTooltips();
    initDeleteConfirmations();
});
