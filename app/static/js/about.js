(() => {

    "use strict";

    const root = document.documentElement;

    const colors = () => {

        const dark = root.dataset.theme === "dark";

        return {
            text: dark ? "#9db0c6" : "#506176",
            grid: dark ? "#22344c" : "#dbe3ec",
            card: dark ? "#0f1c2e" : "#ffffff"
        };

    };


    // =====================================
    // DATASET COMPOSITION CHART
    // =====================================

    const datasetCanvas = document.getElementById("datasetChart");

    if (datasetCanvas) {

        new Chart(datasetCanvas, {

            type: "doughnut",

            data: {

                labels: [
                    "Retained records",
                    "Excluded records"
                ],

                datasets: [{

                    data: [5721, 5334],

                    backgroundColor: [
                        "#0ea5a4",
                        "#94a3b8"
                    ],

                    borderWidth: 0,
                    hoverOffset: 9

                }]

            },

            options: {

                responsive: true,
                maintainAspectRatio: false,
                cutout: "74%",

                plugins: {

                    legend: {
                        display: false
                    },

                    tooltip: {

                        callbacks: {

                            label: function(context) {

                                return context.label +
                                    ": " +
                                    context.raw.toLocaleString();

                            }

                        }

                    }

                }

            }

        });

    }


    // =====================================
    // MODEL PERFORMANCE CHART
    // =====================================

    const performanceCanvas =
        document.getElementById("performanceChart");

    let performanceChart = null;


    function createPerformanceChart() {

        if (!performanceCanvas) return;

        const theme = colors();

        if (performanceChart) {
            performanceChart.destroy();
        }

        performanceChart = new Chart(performanceCanvas, {

            type: "bar",

            data: {

                labels: [
                    "Accuracy",
                    "Precision",
                    "Phishing Recall",
                    "F1 Score",
                    "ROC-AUC"
                ],

                datasets: [

                    {

                        label: "30-feature offline model",

                        data: [
                            96.86,
                            97.27,
                            96.62,
                            96.94,
                            99.57
                        ],

                        backgroundColor: "#0ea5a4",
                        borderRadius: 5,
                        barPercentage: .65

                    },

                    {

                        label: "8-feature live model",

                        data: [
                            75.63,
                            72.67,
                            84.60,
                            78.19,
                            81.70
                        ],

                        backgroundColor: "#6476dc",
                        borderRadius: 5,
                        barPercentage: .65

                    }

                ]

            },

            options: {

                responsive: true,
                maintainAspectRatio: false,

                interaction: {
                    intersect: false,
                    mode: "index"
                },

                plugins: {

                    legend: {
                        display: false
                    },

                    tooltip: {

                        callbacks: {

                            label: function(context) {

                                return context.dataset.label +
                                    ": " +
                                    context.raw.toFixed(2) +
                                    "%";

                            }

                        }

                    }

                },

                scales: {

                    x: {

                        grid: {
                            display: false
                        },

                        ticks: {
                            color: theme.text,
                            font: {
                                size: 10
                            }
                        }

                    },

                    y: {

                        min: 0,
                        max: 100,

                        ticks: {

                            color: theme.text,

                            callback: value => value + "%"

                        },

                        grid: {
                            color: theme.grid
                        }

                    }

                }

            }

        });

    }


    createPerformanceChart();


    // =====================================
    // DARK / LIGHT THEME SUPPORT
    // =====================================

    const observer = new MutationObserver(() => {

        createPerformanceChart();

    });

    observer.observe(root, {

        attributes: true,
        attributeFilter: ["data-theme"]

    });


})();