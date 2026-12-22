document.addEventListener("DOMContentLoaded", () => {

    const search = document.getElementById("historySearch");

    const classification = document.getElementById("classFilter");

    const risk = document.getElementById("riskFilter");

    const tableBody = document.getElementById("historyTableBody");


    if (!search || !classification || !risk || !tableBody) {
        return;
    }


    function applyFilters() {

        const query = search.value.trim().toLowerCase();

        const selectedClassification = classification.value.toLowerCase();

        const selectedRisk = risk.value.toLowerCase();


        const rows = tableBody.querySelectorAll("tr");


        rows.forEach(row => {

            // Ignore loading and empty-state rows.

            if (row.cells.length < 7) {
                return;
            }


            const url = row.cells[1].textContent.toLowerCase();

            const className = row.cells[2].textContent.trim().toLowerCase();

            const riskName = row.cells[4].textContent.trim().toLowerCase();


            const matchesSearch = url.includes(query);

            const matchesClassification =
                !selectedClassification ||
                className === selectedClassification;

            const matchesRisk =
                !selectedRisk ||
                riskName === selectedRisk;


            row.hidden = !(
                matchesSearch &&
                matchesClassification &&
                matchesRisk
            );

        });

    }


    search.addEventListener("input", applyFilters);

    classification.addEventListener("change", applyFilters);

    risk.addEventListener("change", applyFilters);


    // Reapply filters when history data changes.

    const observer = new MutationObserver(applyFilters);

    observer.observe(tableBody, {
        childList: true
    });

});