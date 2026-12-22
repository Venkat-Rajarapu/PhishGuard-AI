document.addEventListener("DOMContentLoaded", () => {

    const $ = id => document.getElementById(id);

    const tableBody = $("historyTableBody");

    const totalScans = $("totalScans");
    const phishingScans = $("phishingScans");
    const legitimateScans = $("legitimateScans");

    const historyMessage = $("historyMessage");

    const modal = $("historyDetailsModal");
    const modalContent = $("historyDetailsContent");

    const closeModal = $("closeHistoryModal");

    const exportCsvBtn = $("exportCsvBtn");
    const newScanBtn = $("newScanBtn");

    let allScans = [];


    /* =====================================
       HTML ESCAPING
    ===================================== */

    function escapeHTML(value) {

        return String(value ?? "").replace(/[&<>"']/g, character => ({

            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"

        })[character]);

    }


    /* =====================================
       DATE FORMATTING
    ===================================== */

    function formatDate(value) {

        if (!value) return "Not available";

        const normalized = String(value);

        const date = new Date(
            normalized.includes("T")
                ? normalized
                : normalized.replace(" ", "T")
        );

        if (Number.isNaN(date.getTime())) {
            return normalized;
        }

        return date.toLocaleString();

    }


    /* =====================================
       PROBABILITY FORMATTING
    ===================================== */

    function formatProbability(value) {

        const number = Number(value);

        if (
            value === null ||
            value === undefined ||
            value === "" ||
            !Number.isFinite(number)
        ) {
            return "N/A";
        }

        return `${number.toFixed(2)}%`;

    }


    /* =====================================
       TABLE ROW
    ===================================== */

    function createRow(scan) {

        const classification = String(
            scan.classification || "Unknown"
        );

        const risk = String(
            scan.risk_level || "Unknown"
        );

        const classificationClass =

            classification.toLowerCase() === "phishing"
                ? "badge-danger"
                : classification.toLowerCase() === "legitimate"
                    ? "badge-success"
                    : "";


        const riskClass = `risk-${risk.toLowerCase()}`;

        const id = Number(scan.id);

        return `

            <tr>

                <td>#${escapeHTML(scan.id)}</td>

                <td class="url-cell"
                    title="${escapeHTML(scan.url)}">

                    ${escapeHTML(scan.url)}

                </td>

                <td>

                    <span class="status-badge ${classificationClass}">

                        ${escapeHTML(classification)}

                    </span>

                </td>

                <td>${formatProbability(scan.phishing_probability)}</td>

                <td>

                    <span class="risk-badge ${riskClass}">

                        ${escapeHTML(risk)}

                    </span>

                </td>

                <td>${escapeHTML(formatDate(scan.created_at))}</td>

                <td>

                    <button
                        type="button"
                        class="btn btn-secondary view-scan-btn"
                        data-id="${Number.isSafeInteger(id) && id > 0 ? id : ""}">

                        View

                    </button>

                </td>

            </tr>

        `;

    }


    /* =====================================
       LOAD HISTORY
    ===================================== */

    async function loadHistory() {

        try {

            const response = await fetch("/api/history/");

            const data = await response.json();


            if (!response.ok || !data.success) {

                throw new Error(
                    data.error || "Unable to load scan history."
                );

            }


            allScans = Array.isArray(data.scans)
                ? data.scans
                : [];


            // Statistics

            totalScans.textContent = allScans.length;


            phishingScans.textContent = allScans.filter(
                scan =>
                    String(scan.classification).toLowerCase() === "phishing"
            ).length;


            legitimateScans.textContent = allScans.filter(
                scan =>
                    String(scan.classification).toLowerCase() === "legitimate"
            ).length;


            // Empty history

            if (allScans.length === 0) {

                tableBody.innerHTML = `

                    <tr>

                        <td colspan="7" class="empty-state">

                            No scans available.
                            Start by scanning a website.

                        </td>

                    </tr>

                `;

                return;

            }


            // Populate table

            tableBody.innerHTML = allScans
                .map(createRow)
                .join("");


        } catch (error) {

            console.error("History loading error:", error);

            tableBody.innerHTML = `

                <tr>

                    <td colspan="7" class="empty-state">

                        Unable to load scan history.
                        Please refresh the page.

                    </td>

                </tr>

            `;

            historyMessage.textContent = error.message;

        }

    }


    /* =====================================
       CSV EXPORT
    ===================================== */

    async function exportCSV() {

        try {

            historyMessage.textContent =
                "Preparing CSV download...";


            const response = await fetch("/api/reports/csv");


            if (!response.ok) {

                throw new Error(
                    "Unable to export scan history."
                );

            }


            const blob = await response.blob();

            const downloadUrl =
                window.URL.createObjectURL(blob);


            const link = document.createElement("a");

            link.href = downloadUrl;

            link.download = "phishguard_scan_history.csv";

            document.body.appendChild(link);

            link.click();

            link.remove();


            setTimeout(() => {

                window.URL.revokeObjectURL(downloadUrl);

            }, 1000);


            historyMessage.textContent =
                "CSV downloaded successfully!";


        } catch (error) {

            console.error("CSV export error:", error);

            historyMessage.textContent = error.message;

        }

    }


    /* =====================================
       PDF DOWNLOAD
    ===================================== */

    async function downloadPDF(scanId) {

        try {

            historyMessage.textContent =
                "Preparing PDF report...";


            const response = await fetch(
                `/api/reports/pdf/${scanId}`
            );


            if (!response.ok) {

                throw new Error(
                    "Unable to generate PDF report."
                );

            }


            const blob = await response.blob();

            const downloadUrl =
                window.URL.createObjectURL(blob);


            const link = document.createElement("a");

            link.href = downloadUrl;

            link.download = `phishguard_scan_${scanId}.pdf`;

            document.body.appendChild(link);

            link.click();

            link.remove();


            setTimeout(() => {

                window.URL.revokeObjectURL(downloadUrl);

            }, 1000);


            historyMessage.textContent =
                "PDF report downloaded successfully!";


        } catch (error) {

            console.error("PDF download error:", error);

            historyMessage.textContent = error.message;

        }

    }


    /* =====================================
       SCAN DETAILS
    ===================================== */

    async function showScanDetails(scanId) {

        try {

            historyMessage.textContent =
                "Loading scan details...";


            const response = await fetch(
                `/api/history/${scanId}`
            );


            const data = await response.json();


            if (!response.ok || !data.success) {

                throw new Error(
                    data.error || "Unable to load scan details."
                );

            }


            const scan = data.scan;


            if (!scan) {

                throw new Error("Scan details were not returned.");

            }


            modalContent.innerHTML = `

                <div class="history-detail-item">

                    <strong>Scan ID</strong>

                    <span>#${escapeHTML(scan.id)}</span>

                </div>


                <div class="history-detail-item">

                    <strong>Website URL</strong>

                    <span>${escapeHTML(scan.url)}</span>

                </div>


                <div class="history-detail-item">

                    <strong>Classification</strong>

                    <span>${escapeHTML(scan.classification)}</span>

                </div>


                <div class="history-detail-item">

                    <strong>Phishing Score</strong>

                    <span>${formatProbability(scan.phishing_probability)}</span>

                </div>


                <div class="history-detail-item">

                    <strong>Legitimate Score</strong>

                    <span>${formatProbability(scan.legitimate_probability)}</span>

                </div>


                <div class="history-detail-item">

                    <strong>Risk Level</strong>

                    <span>${escapeHTML(scan.risk_level)}</span>

                </div>


                <div class="history-detail-item">

                    <strong>Model</strong>

                    <span>${escapeHTML(scan.model_name)}</span>

                </div>


                <div class="history-detail-item">

                    <strong>Scan Date</strong>

                    <span>${escapeHTML(formatDate(scan.created_at))}</span>

                </div>


                <div class="history-detail-explanation">

                    <strong>Explanation</strong>

                    <p>
                        ${escapeHTML(
                            scan.explanation ||
                            "No explanation available."
                        )}
                    </p>

                </div>


                <div class="history-detail-actions">

                    <button
                        type="button"
                        class="btn btn-primary download-pdf-btn"
                        data-id="${Number(scanId)}">

                        ↓ Download PDF Report

                    </button>

                </div>


                <p class="prediction-disclaimer">

                    Experimental URL-only prediction.
                    This score is not a calibrated probability
                    or a guarantee of website safety.

                </p>

            `;


            modal.classList.remove("is-hidden");

            historyMessage.textContent = "";


        } catch (error) {

            console.error("Scan details error:", error);

            historyMessage.textContent = error.message;

        }

    }


    /* =====================================
       TABLE EVENTS
    ===================================== */

    tableBody.addEventListener("click", event => {

        const button = event.target.closest(".view-scan-btn");

        if (!button) return;

        const scanId = Number(button.dataset.id);

        if (!Number.isSafeInteger(scanId) || scanId <= 0) {
            return;
        }

        showScanDetails(scanId);

    });


    /* =====================================
       PDF BUTTON EVENT
    ===================================== */

    modalContent.addEventListener("click", event => {

        const button = event.target.closest(".download-pdf-btn");

        if (!button) return;

        const scanId = Number(button.dataset.id);

        if (!Number.isSafeInteger(scanId) || scanId <= 0) {
            return;
        }

        downloadPDF(scanId);

    });


    /* =====================================
       CSV BUTTON
    ===================================== */

    exportCsvBtn.addEventListener("click", exportCSV);


    /* =====================================
       NEW SCAN
    ===================================== */

    newScanBtn.addEventListener("click", () => {

        window.location.href = "/scanner";

    });


    /* =====================================
       MODAL MANAGEMENT
    ===================================== */

    function hideModal() {

        modal.classList.add("is-hidden");

    }


    closeModal.addEventListener("click", hideModal);


    modal.addEventListener("click", event => {

        if (event.target === modal) {

            hideModal();

        }

    });


    document.addEventListener("keydown", event => {

        if (event.key === "Escape") {

            hideModal();

        }

    });


    /* =====================================
       INITIALIZE
    ===================================== */

    loadHistory();

});