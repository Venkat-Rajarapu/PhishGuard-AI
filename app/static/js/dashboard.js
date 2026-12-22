document.addEventListener("DOMContentLoaded", () => {

    "use strict";

    const API_URL = "/api/dashboard/stats";

    let classificationChart = null;
    let riskChart = null;

    let recentScans = [];


    // =====================================
    // HELPERS
    // =====================================

    function getElement(id) {
        return document.getElementById(id);
    }


    function updateText(id, value) {

        const element = getElement(id);

        if (element) {
            element.textContent = String(value ?? 0);
        }

    }


    function escapeHtml(value) {

        return String(value ?? "").replace(/[&<>"']/g, char => ({

            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"

        })[char]);

    }


    function safeNumber(value) {

        const number = Number(value);

        return Number.isFinite(number) ? number : 0;

    }


    function formatNumber(value) {

        return safeNumber(value).toLocaleString("en-IN");

    }


    function normalize(value) {

        return String(value ?? "").trim().toLowerCase();

    }


    // =====================================
    // CLASSIFICATION NORMALIZATION
    // =====================================

    function getClassificationClass(value) {

        const classification = normalize(value);

        if (classification === "phishing") {
            return "phishing";
        }

        if (classification === "legitimate") {
            return "legitimate";
        }

        return "unknown";

    }


    function getRiskClass(value) {

        const risk = normalize(value);

        if (risk === "low") return "low";

        if (risk === "moderate") return "moderate";

        if (risk === "high") return "high";

        if (risk === "critical") return "critical";

        return "unknown";

    }


    // =====================================
    // KPI STATISTICS
    // =====================================

    function updateStatistics(data) {

        updateText(
            "totalScans",
            formatNumber(data.total_scans)
        );

        updateText(
            "phishingScans",
            formatNumber(data.phishing_detections)
        );

        updateText(
            "legitimateScans",
            formatNumber(data.legitimate_scans)
        );

        updateText(
            "detectionRate",
            `${safeNumber(data.detection_rate).toFixed(2)}%`
        );

    }


    // =====================================
    // THEME COLORS
    // =====================================

    function getThemeColors() {

        const styles = getComputedStyle(
            document.documentElement
        );

        return {

            text:
                styles.getPropertyValue("--text-secondary").trim(),

            border:
                styles.getPropertyValue("--border-color").trim(),

            card:
                styles.getPropertyValue("--card-bg").trim()

        };

    }


    // =====================================
    // CLASSIFICATION CHART
    // =====================================

    function renderClassificationChart(distribution) {

        const canvas = getElement("classificationChart");

        if (!canvas || typeof Chart === "undefined") return;

        const colors = getThemeColors();

        const phishing = safeNumber(distribution.phishing);

        const legitimate = safeNumber(distribution.legitimate);

        const total = phishing + legitimate;

        updateText(
            "classificationTotal",
            formatNumber(total)
        );

        updateText(
            "chartPhishingCount",
            formatNumber(phishing)
        );

        updateText(
            "chartLegitimateCount",
            formatNumber(legitimate)
        );

        if (classificationChart) {
            classificationChart.destroy();
        }

        classificationChart = new Chart(canvas, {

            type: "doughnut",

            data: {

                labels: [
                    "Phishing",
                    "Legitimate"
                ],

                datasets: [{

                    data: [phishing, legitimate],

                    backgroundColor: [
                        "#e34f5f",
                        "#16a36a"
                    ],

                    borderColor: colors.card,

                    borderWidth: 4,

                    hoverOffset: 8

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                cutout: "76%",

                plugins: {

                    legend: {
                        display: false
                    },

                    tooltip: {

                        callbacks: {

                            label(context) {

                                const value = context.raw || 0;

                                const percentage = total
                                    ? (value / total) * 100
                                    : 0;

                                return `${context.label}: ${formatNumber(value)} (${percentage.toFixed(1)}%)`;

                            }

                        }

                    }

                }

            }

        });

    }


    // =====================================
    // RISK DISTRIBUTION CHART
    // =====================================

    function renderRiskChart(distribution) {

        const canvas = getElement("riskChart");

        if (!canvas || typeof Chart === "undefined") return;

        const colors = getThemeColors();

        const values = {

            Low: safeNumber(distribution.Low),

            Moderate: safeNumber(distribution.Moderate),

            High: safeNumber(distribution.High),

            Critical: safeNumber(distribution.Critical)

        };


        updateText("riskLow", formatNumber(values.Low));

        updateText("riskModerate", formatNumber(values.Moderate));

        updateText("riskHigh", formatNumber(values.High));

        updateText("riskCritical", formatNumber(values.Critical));


        if (riskChart) {
            riskChart.destroy();
        }


        riskChart = new Chart(canvas, {

            type: "bar",

            data: {

                labels: [
                    "Low",
                    "Moderate",
                    "High",
                    "Critical"
                ],

                datasets: [{

                    data: [

                        values.Low,
                        values.Moderate,
                        values.High,
                        values.Critical

                    ],

                    backgroundColor: [

                        "#16a36a",
                        "#e4a52d",
                        "#ed8735",
                        "#e34f5f"

                    ],

                    borderRadius: 6,

                    maxBarThickness: 48

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                plugins: {

                    legend: {
                        display: false
                    }

                },

                scales: {

                    x: {

                        grid: {
                            display: false
                        },

                        ticks: {
                            color: colors.text,
                            font: {
                                size: 10
                            }
                        }

                    },

                    y: {

                        beginAtZero: true,

                        ticks: {

                            color: colors.text,

                            precision: 0

                        },

                        grid: {
                            color: colors.border
                        }

                    }

                }

            }

        });

    }


    // =====================================
    // SECURITY INSIGHTS
    // =====================================

    function renderInsights(data) {

        const phishing = safeNumber(data.phishing_detections);

        const legitimate = safeNumber(data.legitimate_scans);

        const total = safeNumber(data.total_scans);

        const risk = data.risk_distribution || {};


        let dominant = "No data";

        let description = "Scan records will appear here.";


        if (total > 0) {

            if (phishing > legitimate) {

                dominant = "Phishing";

                description =
                    `${((phishing / total) * 100).toFixed(1)}% of recorded scans are classified as phishing.`;

            }

            else if (legitimate > phishing) {

                dominant = "Legitimate";

                description =
                    `${((legitimate / total) * 100).toFixed(1)}% of recorded scans are classified as legitimate.`;

            }

            else {

                dominant = "Equal distribution";

                description =
                    "Phishing and legitimate classifications are equal.";

            }

        }


        updateText("dominantClassification", dominant);

        updateText("dominantDescription", description);


        const high = safeNumber(risk.High);

        const critical = safeNumber(risk.Critical);

        const highRisk = high + critical;


        updateText(
            "highRiskInsight",
            formatNumber(highRisk)
        );


        updateText(

            "highRiskDescription",

            `${formatNumber(high)} high-risk and ${formatNumber(critical)} critical-risk records.`

        );


        updateText(
            "activityInsight",
            formatNumber(total)
        );

    }


    // =====================================
    // RECENT SCAN TABLE
    // =====================================

    function renderRecentScans(scans) {

        const tbody = getElement("recentScansBody");

        if (!tbody) return;

        recentScans = Array.isArray(scans) ? scans : [];


        updateText(
            "recordCount",
            `${recentScans.length} records`
        );


        if (recentScans.length === 0) {

            tbody.innerHTML = `

                <tr>
                    <td colspan="5" class="dash-empty-state">

                        <strong>No scan records available</strong>

                        <p>Start by analyzing a website URL.</p>

                        <a href="/scanner" class="dash-view-all">
                            Open URL Scanner →
                        </a>

                    </td>
                </tr>

            `;

            return;

        }


        displayFilteredScans(recentScans);

    }


    function displayFilteredScans(scans) {

        const tbody = getElement("recentScansBody");

        if (!tbody) return;


        if (scans.length === 0) {

            tbody.innerHTML = `

                <tr>
                    <td colspan="5" class="dash-empty-state">
                        No matching scan records found.
                    </td>
                </tr>

            `;

            return;

        }


        tbody.innerHTML = scans.map(scan => {

            const classification =
                String(scan.classification || "Unknown");

            const risk =
                String(scan.risk_level || "Unknown");

            const score =
                safeNumber(scan.phishing_probability);

            const classificationClass =
                getClassificationClass(classification);

            const riskClass =
                getRiskClass(risk);


            return `

                <tr>

                    <td class="dashboard-url-cell">
                        ${escapeHtml(scan.url || "Unknown URL")}
                    </td>

                    <td>

                        <span class="dashboard-status-badge ${classificationClass}">
                            ${escapeHtml(classification)}
                        </span>

                    </td>

                    <td class="dashboard-score-cell">
                        ${score.toFixed(2)}%
                    </td>

                    <td>

                        <span class="dashboard-risk-badge ${riskClass}">
                            ${escapeHtml(risk)}
                        </span>

                    </td>

                    <td class="dashboard-id-cell">
                        #${escapeHtml(scan.id)}
                    </td>

                </tr>

            `;

        }).join("");

    }


    // =====================================
    // TABLE SEARCH
    // =====================================

    const searchInput = getElement("dashboardSearch");

    if (searchInput) {

        searchInput.addEventListener("input", () => {

            const query = normalize(searchInput.value);

            const filtered = recentScans.filter(scan => {

                return [

                    scan.url,
                    scan.classification,
                    scan.risk_level,
                    scan.id

                ].some(value => normalize(value).includes(query));

            });


            updateText(
                "recordCount",
                `${filtered.length} of ${recentScans.length} records`
            );


            displayFilteredScans(filtered);

        });

    }


    // =====================================
    // THEME REFRESH
    // =====================================

    function refreshCharts() {

        if (!window.dashboardData) return;

        renderClassificationChart(

            window.dashboardData.classification_distribution || {}

        );

        renderRiskChart(

            window.dashboardData.risk_distribution || {}

        );

    }


    const themeButton = getElement("themeToggle");

    if (themeButton) {

        themeButton.addEventListener("click", () => {

            requestAnimationFrame(refreshCharts);

        });

    }


    // =====================================
    // LOAD DASHBOARD DATA
    // =====================================

    async function loadDashboard() {

        const tbody = getElement("recentScansBody");

        try {

            const response = await fetch(API_URL, {

                method: "GET",

                headers: {
                    "Accept": "application/json"
                },

                cache: "no-store"

            });


            if (!response.ok) {

                throw new Error(
                    `Dashboard API failed: ${response.status}`
                );

            }


            const data = await response.json();


            if (!data.success) {

                throw new Error(
                    data.error || "Dashboard data unavailable."
                );

            }


            window.dashboardData = data;


            // Update KPI cards

            updateStatistics(data);


            // Update charts

            renderClassificationChart(

                data.classification_distribution || {}

            );

            renderRiskChart(

                data.risk_distribution || {}

            );


            // Update insights

            renderInsights(data);


            // Update recent activity

            renderRecentScans(data.recent_scans || []);


            console.info(
                "PhishGuard AI dashboard loaded successfully."
            );


        } catch (error) {

            console.error(
                "Dashboard loading error:",
                error
            );


            if (tbody) {

                tbody.innerHTML = `

                    <tr>
                        <td colspan="5" class="dash-empty-state">

                            Unable to load dashboard data.

                            <br>

                            <button
                                type="button"
                                id="dashboardRetry"
                                style="margin-top:12px"
                            >
                                Retry
                            </button>

                        </td>
                    </tr>

                `;


                const retryButton = getElement("dashboardRetry");

                if (retryButton) {

                    retryButton.addEventListener(
                        "click",
                        loadDashboard
                    );

                }

            }

        }

    }


    // =====================================
    // INITIALIZE
    // =====================================

    loadDashboard();


});