/**
 * Dashboard URL scanner — POST /scan/check, show dark result card
 */
(function () {
    const form = document.getElementById("scanForm");
    const resultDiv = document.getElementById("scanResult");
    const urlInput = document.getElementById("urlInput");

    if (!form || !resultDiv) return;

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const url = urlInput.value.trim();
        if (!url) return alert("Please enter a URL.");

        resultDiv.classList.remove("d-none");
        resultDiv.innerHTML = `
            <div class="text-center py-4">
                <div class="spinner-border text-cyan" style="color: var(--cyber-cyan) !important"></div>
                <p class="mt-2 text-muted">Running ML threat analysis...</p>
            </div>`;

        try {
            const res = await fetch("/scan/check", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ url }),
            });
            const data = await res.json();

            if (!data.success) {
                resultDiv.innerHTML = `<div class="alert alert-warning">${escapeHtml(data.message)}</div>`;
                return;
            }

            resultDiv.innerHTML = buildDarkResultHtml(data);

            // Refresh charts if scan saved
            if (data.scan_id && typeof window.refreshDashboardCharts === "function") {
                window.refreshDashboardCharts();
            }
        } catch (err) {
            resultDiv.innerHTML = `<div class="alert alert-danger">Scan failed. Please try again.</div>`;
        }
    });
})();
