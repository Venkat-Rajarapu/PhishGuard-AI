/* =========================================
   PHISHGUARD AI - URL SCANNER
========================================= */

try {
    if (localStorage.getItem("phishguard-theme") === "dark") {
        document.documentElement.dataset.theme = "dark";
    }
} catch (error) {
    // Continue with the default theme.
}


document.addEventListener("DOMContentLoaded", () => {

    const $ = (id) => document.getElementById(id);

    const root = document.documentElement;


    /* =====================================
       FEATURE DEFINITIONS
    ===================================== */

    const FEATURES = {
        having_IP_Address:
            "An IP address used instead of a domain name.",

        URL_Length:
            "The overall length of the website address.",

        Shortining_Service:
            "Use of a URL shortening service.",

        having_At_Symbol:
            "An @ symbol appearing in the URL.",

        double_slash_redirecting:
            "An additional double slash that may indicate redirection.",

        Prefix_Suffix:
            "A hyphen appearing in the domain name.",

        having_Sub_Domain:
            "The number of subdomain levels in the address.",

        HTTPS_token:
            "The text HTTPS appearing inside the domain name."
    };


    /* =====================================
       FEATURE RENDERING
    ===================================== */

    function addItem(list, name, value) {

        const item = document.createElement("div");

        const title = document.createElement("strong");

        const detail = document.createElement("span");

        item.className = "item";

        title.textContent = name.replaceAll("_", " ");

        detail.textContent = String(value);

        item.append(title, detail);

        list.appendChild(item);
    }


    Object.entries(FEATURES).forEach(([name, meaning]) => {
        addItem($("featureGuide"), name, meaning);
    });


    /* =====================================
       THEME MANAGEMENT
    ===================================== */

    function labelTheme() {

        const isDark = root.dataset.theme === "dark";

        $("themeToggle").innerHTML = isDark
            ? "☀ <span>Light mode</span>"
            : "◐ <span>Dark mode</span>";
    }


    $("themeToggle").addEventListener("click", () => {

        root.dataset.theme =
            root.dataset.theme === "dark" ? "light" : "dark";

        try {
            localStorage.setItem(
                "phishguard-theme",
                root.dataset.theme
            );
        } catch (error) {
            // Theme still works for the current page.
        }

        labelTheme();

    });


    labelTheme();


    /* =====================================
       ERROR HANDLING
    ===================================== */

    function showError(message) {

        $("scannerMessage").textContent = message;

        $("scannerMessage").hidden = false;
    }


    /* =====================================
       LOADING STATE
    ===================================== */

    function setLoading(isLoading) {

        $("scanButton").disabled = isLoading;

        $("scanButton").innerHTML = isLoading
            ? "<span>◌</span> Scanning..."
            : "<span>⌕</span> Scan Website";

        $("loadingPanel").hidden = !isLoading;

        if (isLoading) {

            $("resultPanel").hidden = true;

        }
    }


    /* =====================================
       PROBABILITY DISPLAY
    ===================================== */

    function showScore(textId, barId, value) {

        const number = Number(value);

        const valid =
            value !== null &&
            value !== undefined &&
            value !== "" &&
            Number.isFinite(number);

        $(textId).textContent = valid
            ? `${number.toFixed(2)}%`
            : "N/A";

        $(barId).style.width = valid
            ? `${Math.min(100, Math.max(0, number))}%`
            : "0%";
    }


    /* =====================================
       RESULT DISPLAY
    ===================================== */

    function showResult(data) {

        const kind = String(
            data.classification || "unknown"
        ).toLowerCase();


        // Classification

        $("classificationText").textContent =
            data.classification || "Unknown";


        $("classificationDescription").textContent =

            kind === "phishing"
                ? "The model identified characteristics associated with phishing websites."

                : kind === "legitimate"
                    ? "The model classified this URL as legitimate based on the available URL features."

                    : "The server did not return a recognized classification.";


        $("classificationCard").className =
            `verdict ${kind}`;


        $("classificationIcon").textContent =

            kind === "legitimate"
                ? "✓"
                : kind === "phishing"
                    ? "!"
                    : "◇";


        // Probability scores

        showScore(
            "phishingScore",
            "phishingBar",
            data.phishing_probability
        );


        showScore(
            "legitimateScore",
            "legitimateBar",
            data.legitimate_probability
        );


        // Risk level

        const risk = String(
            data.risk_level || "Unknown"
        );

        $("riskLevel").textContent = risk;

        $("riskLevel").className =
            `risk-${risk.toLowerCase()}`;


        // Scan ID

        $("scanId").textContent =
            data.scan_id ? `Scan ID: #${data.scan_id}` : "";


        // Extracted features

        const features =
            data.extracted_features ||
            data.features ||
            data.observed_features ||
            {};


        $("featureList").replaceChildren();


        let count = 0;


        Object.keys(FEATURES).forEach((name) => {

            if (
                features[name] === null ||
                features[name] === undefined
            ) {
                return;
            }

            addItem(
                $("featureList"),
                name,
                features[name]
            );

            count++;

        });


        if (count === 0) {

            $("featureList").textContent =
                "No extracted feature values were returned.";

        }


        $("featureCount").textContent = `${count} / 8`;


        // Unavailable features

        $("unavailableFeatures").textContent =

            Array.isArray(data.unavailable_features)

                ? `${data.unavailable_features.length} of the original 30 dataset features are unavailable from URL text alone. They were not used in this prediction.`

                : "";


        // Prediction note

        $("predictionNote").textContent =

            data.prediction_note ||

            "This is an experimental URL-only prediction, not a guarantee of website safety.";


        // Display results

        $("resultPanel").hidden = false;

        $("resultPanel").scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    }


    /* =====================================
       URL SCAN SUBMISSION
    ===================================== */

    $("scannerForm").addEventListener(
        "submit",
        async (event) => {

            event.preventDefault();

            $("scannerMessage").hidden = true;


            const url = $("urlInput").value.trim();


            if (!url) {

                showError("Please enter a website URL.");

                return;

            }


            setLoading(true);


            try {

                const response = await fetch("/api/scan", {

                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({ url })

                });


                const data = await response.json().catch(() => null);


                if (!data) {

                    throw new Error(
                        `The scan service returned an unreadable response (HTTP ${response.status}).`
                    );

                }


                if (!response.ok || !data.success) {

                    throw new Error(
                        data.error || "Unable to scan this URL."
                    );

                }


                showResult(data);


            } catch (error) {

                showError(
                    error.message ||
                    "An unexpected error occurred."
                );


            } finally {

                setLoading(false);

            }

        }
    );


    /* =====================================
       NEW SCAN
    ===================================== */

    $("newScanButton").addEventListener("click", () => {

        $("resultPanel").hidden = true;

        $("scannerMessage").hidden = true;

        $("urlInput").value = "";

        $("urlInput").focus();

        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });

    });


});