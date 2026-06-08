/**
 * Email Phishing Analyzer — displays keyword + risk score results
 */

(function () {
    const form = document.getElementById("emailForm");
    const resultDiv = document.getElementById("emailResult");
    if (!form || !resultDiv) return;

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        resultDiv.classList.remove("d-none");
        resultDiv.innerHTML = `
            <div class="text-center py-4">
                <div class="spinner-border" style="color: var(--cyber-cyan)"></div>
                <p class="mt-2 text-muted">Analyzing keywords, login phrases, and URLs...</p>
            </div>`;

        try {
            const res = await fetch("/email/analyze", {
                method: "POST",
                body: new FormData(form),
            });
            const data = await res.json();

            if (!data.success) {
                resultDiv.innerHTML = `<div class="alert alert-warning">${esc(data.message || "Analysis failed")}</div>`;
                return;
            }

            resultDiv.innerHTML = buildEmailResultHtml(data);
        } catch (err) {
            resultDiv.innerHTML = `<div class="alert alert-danger">Error analyzing email.</div>`;
        }
    });

    function buildEmailResultHtml(data) {
        const risk = data.risk_score || 0;
        const level = data.risk_level || "low";
        const barClass = risk >= 70 ? "danger" : risk >= 40 ? "warning" : "success";

        const breakdown = data.score_breakdown || {};
        const suspKw = (data.suspicious_keywords || []).map((k) => `<span class="badge bg-secondary me-1">${esc(k)}</span>`).join("") || "<span class='text-muted'>None</span>";
        const loginKw = (data.fake_login_keywords || []).map((k) => `<span class="badge bg-warning text-dark me-1">${esc(k)}</span>`).join("") || "<span class='text-muted'>None</span>";

        const linksHtml = (data.link_results || []).map((l) => `
            <li class="list-group-item d-flex justify-content-between align-items-center bg-transparent text-light border-secondary">
                <small class="text-truncate me-2" style="max-width:70%">${esc(l.url)}</small>
                <span class="badge badge-${l.label}">${l.label} (${l.confidence}%)</span>
            </li>`).join("");

        const detailsHtml = (data.details || []).map((d) => `<li>${esc(d)}</li>`).join("");
        const tipsHtml = (data.tips || []).map((t) => `<li>${esc(t)}</li>`).join("");

        return `
        <div class="result-card-dark ${level === 'high' ? 'is-phishing' : level === 'medium' ? '' : 'is-safe'}">
            <div class="result-header">
                <div class="result-status-icon">
                    <i class="bi bi-envelope-exclamation${level === 'high' ? '-fill text-danger' : ''}"></i>
                </div>
                <div>
                    <span class="result-badge badge-${level === 'high' ? 'phishing' : 'safe'}">${level.toUpperCase()} RISK</span>
                    <p class="result-message mb-0">${esc(data.message)}</p>
                </div>
            </div>

            <div class="risk-meter">
                <div class="d-flex justify-content-between mb-1">
                    <span class="fw-semibold">Phishing Risk Score</span>
                    <span class="risk-value risk-${barClass}">${risk}%</span>
                </div>
                <div class="progress cyber-progress">
                    <div class="progress-bar bg-${barClass}" style="width:${risk}%"></div>
                </div>
            </div>

            <div class="row g-2 result-metrics mb-3">
                <div class="col-6 col-md-3"><div class="metric-box"><small>Keywords</small><strong>${breakdown.suspicious_keyword_score || 0}</strong></div></div>
                <div class="col-6 col-md-3"><div class="metric-box"><small>Fake Login</small><strong class="text-warning">${breakdown.fake_login_score || 0}</strong></div></div>
                <div class="col-6 col-md-3"><div class="metric-box"><small>Sender</small><strong>${breakdown.sender_score || 0}</strong></div></div>
                <div class="col-6 col-md-3"><div class="metric-box"><small>URLs</small><strong class="text-danger">${breakdown.url_score || 0}</strong></div></div>
            </div>

            <h6 class="text-cyan"><i class="bi bi-exclamation-triangle"></i> Suspicious Keywords</h6>
            <p class="mb-3">${suspKw}</p>

            <h6 class="text-warning"><i class="bi bi-key"></i> Fake Login Phrases</h6>
            <p class="mb-3">${loginKw}</p>

            ${(data.sender_issues || []).length ? `<p class="small text-muted mb-3"><strong>Sender:</strong> ${esc(data.sender_issues.join("; "))}</p>` : ""}

            <h6><i class="bi bi-link-45deg"></i> Links (${data.links_found || 0}, suspicious: ${data.suspicious_links || 0})</h6>
            <ul class="list-group list-group-flush mb-3">${linksHtml || "<li class='text-muted'>No URLs found</li>"}</ul>

            <h6>Analysis Details</h6>
            <ul class="small">${detailsHtml}</ul>

            <h6 class="mt-2">Safety Tips</h6>
            <ul class="small text-muted">${tipsHtml}</ul>
        </div>`;
    }

    function esc(text) {
        const d = document.createElement("div");
        d.textContent = text;
        return d.innerHTML;
    }
})();
