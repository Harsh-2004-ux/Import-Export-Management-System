/* Initializes the Chart.js visuals on the Owner / Manager dashboards.
   Reads data from `data-*` attributes on #dashboardData so this file
   has no server-side templating inside it. */
(function () {
  "use strict";

  function getData() {
    const el = document.getElementById("dashboardData");
    if (!el) return null;
    return {
      months: JSON.parse(el.dataset.months || "[]"),
      imports: JSON.parse(el.dataset.imports || "[]"),
      exports: JSON.parse(el.dataset.exports || "[]"),
      profit: JSON.parse(el.dataset.profit || "[]"),
      topLabels: JSON.parse(el.dataset.topLabels || "[]"),
      topValues: JSON.parse(el.dataset.topValues || "[]"),
      paymentLabels: JSON.parse(el.dataset.paymentLabels || "[]"),
      paymentValues: JSON.parse(el.dataset.paymentValues || "[]"),
    };
  }

  document.addEventListener("DOMContentLoaded", function () {
    if (typeof Chart === "undefined") return;
    const data = getData();
    if (!data) return;

    Chart.defaults.font.family = "Inter, sans-serif";
    Chart.defaults.color = "#64748B";

    const importExportCtx = document.getElementById("importExportChart");
    if (importExportCtx) {
      new Chart(importExportCtx, {
        type: "bar",
        data: {
          labels: data.months,
          datasets: [
            { label: "Imports", data: data.imports, backgroundColor: "#0B3D62", borderRadius: 6 },
            { label: "Exports", data: data.exports, backgroundColor: "#12A594", borderRadius: 6 },
          ],
        },
        options: {
          responsive: true,
          plugins: { legend: { position: "bottom" } },
          scales: { y: { beginAtZero: true } },
        },
      });
    }

    const profitCtx = document.getElementById("profitChart");
    if (profitCtx && data.profit.length) {
      new Chart(profitCtx, {
        type: "line",
        data: {
          labels: data.months,
          datasets: [{
            label: "Profit / Loss",
            data: data.profit,
            borderColor: "#F0A500",
            backgroundColor: "rgba(240,165,0,0.12)",
            fill: true,
            tension: 0.35,
            pointRadius: 3,
          }],
        },
        options: { responsive: true, plugins: { legend: { display: false } } },
      });
    }

    const topProductsCtx = document.getElementById("topProductsChart");
    if (topProductsCtx && data.topLabels.length) {
      new Chart(topProductsCtx, {
        type: "bar",
        data: {
          labels: data.topLabels,
          datasets: [{ label: "Units Exported", data: data.topValues, backgroundColor: "#2FC5B3", borderRadius: 6 }],
        },
        options: { indexAxis: "y", responsive: true, plugins: { legend: { display: false } } },
      });
    }

    const paymentCtx = document.getElementById("paymentStatusChart");
    if (paymentCtx && data.paymentLabels.length) {
      new Chart(paymentCtx, {
        type: "doughnut",
        data: {
          labels: data.paymentLabels,
          datasets: [{ data: data.paymentValues, backgroundColor: ["#1F9D55", "#F0A500", "#2F86D6"] }],
        },
        options: { responsive: true, plugins: { legend: { position: "bottom" } }, cutout: "65%" },
      });
    }
  });
})();
