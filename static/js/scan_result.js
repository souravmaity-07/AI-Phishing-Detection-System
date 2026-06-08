/**
 * Shared dark-theme scan result HTML builder
 * Used by dashboard scanner and URL scan page
 */

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

function buildDarkResultHtml(data) {
    const isPhishing = data.label === "phishing";
    const risk = data.risk_score || 0;
    const barClass = risk >= 70 ? "danger" : risk >= 40 ? "warning" : "success";
    const icon = isPhishing
        ? "bi-exclamation-octagon-fill text-danger"
        : "bi-shield-check text-success";
    const cardClass = isPhishing ? "is-phishing" : "is-safe";
    const badgeClass = data.label;

    const detailsList = (data.details || [])
        .map((d) => `<li>${escapeHtml(d)}</li>`)
        .join("");

    return `
    <div class="result-card-dark ${cardClass}">
        <div class="result-header">
            <div class="result-status-icon"><i class="bi ${icon}"></i></div>
            <div>
                <span class="result-badge badge-${badgeClass}">${data.label.toUpperCase()}</span>
                <p class="result-message mb-0">${escapeHtml(data.message || "")}</p>
            </div>
            ${data.scan_id ? `<span class="result-id">#${data.scan_id}</span>` : ""}
        </div>
        <div class="result-url">
            <small class="text-muted">Analyzed URL</small>
            <code>${escapeHtml(data.url)}</code>
        </div>
        <div class="risk-meter">
            <div class="d-flex justify-content-between mb-1">
                <span class="fw-semibold">Risk Score</span>
                <span class="risk-value risk-${barClass}">${risk}%</span>
            </div>
            <div class="progress cyber-progress">
                <div class="progress-bar bg-${barClass}" style="width: ${risk}%"></div>
            </div>
            <small class="text-muted">Level: <strong class="text-${barClass}">${(data.risk_level || "low").toUpperCase()}</strong></small>
        </div>
        <div class="row g-2 result-metrics">
            <div class="col-4"><div class="metric-box"><small>Confidence</small><strong>${data.confidence}%</strong></div></div>
            <div class="col-4"><div class="metric-box"><small>Phishing</small><strong class="text-danger">${data.phishing_probability}%</strong></div></div>
            <div class="col-4"><div class="metric-box"><small>Safe</small><strong class="text-success">${data.safe_probability}%</strong></div></div>
        </div>
        ${detailsList ? `<div class="result-details"><h6><i class="bi bi-list-check"></i> Analysis</h6><ul>${detailsList}</ul></div>` : ""}
    </div>`;
}
