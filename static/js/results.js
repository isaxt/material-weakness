// Experiment results: bar chart of the average "would you buy" score per version.

(function () {
  const el = document.getElementById('exp-data');
  if (!el) return;
  const exp = JSON.parse(el.textContent);
  const names = { honest: 'Honest', investor_day: 'Investor Day', earnings_miss: 'Earnings Miss' };
  new Chart(document.getElementById('buy-chart'), {
    type: 'bar',
    data: {
      labels: exp.by_mood.map((r) => `${names[r.mood]} (n=${r.n})`),
      datasets: [{ label: 'Avg. buy score', data: exp.by_mood.map((r) => r.buy_mean),
                   backgroundColor: ['#111114', '#00A876', '#B9A6E8'], borderRadius: 6 }],
    },
    options: {
      responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } },
      // 1 to 5 is the whole answer scale, so this axis isn't truncated
      scales: { y: { min: 1, max: 5, title: { display: true, text: '1 very unlikely · 5 very likely' } } },
    },
  });
})();
