/**
 * URL Scanner — AJAX form handler
 * Calls POST /scan/check and displays phishing/safe + risk score
 * Falls back to normal form POST if JavaScript is disabled
 */

(function () {
    const form = document.getElementById("scanForm");
    const resultDiv = document.getElementById("scanResult");
    const urlInput = document.getElementById("urlInput");

    if (!form || !resultDiv) return;

    form.addEventListener("submit", async function (event) {
        // Use AJAX for smoother UX; remove next line to use only server POST
        event.preventDefault();

        const url = urlInput.value.trim();
        if (!url) {
            alert("Please enter a URL.");
            return;
        }

        resultDiv.classList.remove("d-none");
        resultDiv.innerHTML =
            '<div class="text-center py-4"><div class="spinner-border text-primary"></div><p class="mt-2">Analyzing URL with ML model...</p></div>';

        try {
            const response = await fetch("/scan/check", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ url: url }),
            });

            const data = await response.json();

            if (!data.success) {
                resultDiv.innerHTML = `<div class="alert alert-warning">${escapeHtml(data.message)}</div>`;
                return;
            }

            resultDiv.innerHTML = typeof buildDarkResultHtml === "function"
                ? buildDarkResultHtml(data)
                : buildResultHtml(data);
            resultDiv.scrollIntoView({ behavior: "smooth", block: "nearest" });
        } catch (error) {
            resultDiv.innerHTML =
                '<div class="alert alert-danger">Scan failed. Check server is running and you are logged in.</div>';
        }
    });

    function buildResultHtml(data) {
        const isPhishing = data.label === "phishing";
        const cardClass = isPhishing ? "result-phishing border-danger" : "result-safe border-success";
        const badgeClass = isPhishing ? "danger" : "success";
        const risk = data.risk_score || 0;
        const barClass = risk >= 70 ? "bg-danger" : risk >= 40 ? "bg-warning" : "bg-success";

        const detailsList = (data.details || [])
            .map((d) => `<li>${escapeHtml(d)}</li>`)
            .join("");

        return `
        <div class="card ${cardClass} shadow-sm scan-result-card mt-3">
            <div class="card-body">
                <h4><span class="badge bg-${badgeClass}">${data.label.toUpperCase()}</span></h4>
                <p class="text-muted">${escapeHtml(data.message)}</p>
                ${data.scan_id ? `<small class="text-muted">Saved as scan #${data.scan_id}</small>` : ""}
                <hr>
                <p><strong>URL:</strong> <code>${escapeHtml(data.url)}</code></p>

                <div class="mb-3">
                    <div class="d-flex justify-content-between">
                        <strong>Risk Score</strong>
                        <span class="fw-bold">${risk}%</span>
                    </div>
                    <div class="progress" style="height: 22px;">
                        <div class="progress-bar ${barClass}" style="width: ${risk}%">${risk}%</div>
                    </div>
                    <small class="text-muted">Risk level: <strong>${(data.risk_level || "low").toUpperCase()}</strong></small>
                </div>

                <div class="row g-2 mb-3">
                    <div class="col-4"><div class="p-2 bg-light rounded text-center"><small>Confidence</small><br><strong>${data.confidence}%</strong></div></div>
                    <div class="col-4"><div class="p-2 bg-light rounded text-center"><small>Phishing %</small><br><strong class="text-danger">${data.phishing_probability}%</strong></div></div>
                    <div class="col-4"><div class="p-2 bg-light rounded text-center"><small>Safe %</small><br><strong class="text-success">${data.safe_probability}%</strong></div></div>
                </div>

                ${data.model_name ? `<p class="small text-muted">Model: ${escapeHtml(data.model_name)}</p>` : ""}
                ${detailsList ? `<h6>Analysis Details</h6><ul>${detailsList}</ul>` : ""}
            </div>
        </div>`;
    }

    function escapeHtml(text) {
        const div = document.createElement("div");
        div.textContent = text;
        return div.innerHTML;
    }
})();
