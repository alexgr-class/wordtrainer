(function () {
  const data = window.DAILY_ACTIVITY || [];
  if (!data.length || typeof Chart === "undefined") return;

  const labels = data.map((d) => d.date);
  const totals = data.map((d) => d.total);
  const accuracies = data.map((d) => d.accuracy);

  const answersCtx = document.getElementById("answersChart");
  if (answersCtx) {
    new Chart(answersCtx, {
      type: "bar",
      data: {
        labels: labels,
        datasets: [
          {
            label: "Ответов",
            data: totals,
            backgroundColor: "rgba(13, 110, 253, 0.7)",
            borderColor: "rgba(13, 110, 253, 1)",
            borderWidth: 1,
          },
        ],
      },
      options: {
        responsive: true,
        scales: {
          y: { beginAtZero: true, ticks: { precision: 0 } },
        },
      },
    });
  }

  const accuracyCtx = document.getElementById("accuracyChart");
  if (accuracyCtx) {
    new Chart(accuracyCtx, {
      type: "line",
      data: {
        labels: labels,
        datasets: [
          {
            label: "Точность (%)",
            data: accuracies,
            borderColor: "rgba(25, 135, 84, 1)",
            backgroundColor: "rgba(25, 135, 84, 0.15)",
            fill: true,
            tension: 0.25,
          },
        ],
      },
      options: {
        responsive: true,
        scales: {
          y: { beginAtZero: true, max: 100 },
        },
      },
    });
  }
})();
