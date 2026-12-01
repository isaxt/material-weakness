// Draws one Spin Dashboard chart spec with Chart.js. Used by the Spin Dashboard and the
// "Would you buy it?" experiment, so both pages draw charts the exact same way.

const PALETTES = {
  honest: { line: '#111114', fill: 'rgba(35,55,230,0.06)', forecast: '#9CA3AF' },
  bull:   { line: '#00B37E', fill: 'rgba(0,179,126,0.18)',   forecast: '#00E0A0' },
  pastel: { line: '#B9A6E8', fill: 'rgba(185,166,232,0.20)', forecast: '#F4B6C2' },
  calm:   { line: '#94A3B8', fill: 'rgba(148,163,184,0.10)', forecast: '#2337E6' },
};

function drawSpinChart(canvas, spec, oldChart) {
  const pal = PALETTES[spec.palette] || PALETTES.honest;
  // build the x labels and line up the forecast after the history
  let labels = spec.labels.slice();
  let history = spec.values.slice();
  let forecast = [];
  if (spec.forecast_only) {
    forecast = [spec.values[0], ...spec.forecast];
  } else if (spec.forecast.length) {
    const future = spec.forecast.map((_, i) => `+${i + 1}d`);
    labels = labels.concat(future);
    forecast = new Array(history.length - 1).fill(null)
      .concat([history[history.length - 1]], spec.forecast);
    history = history.concat(new Array(spec.forecast.length).fill(null));
  }

  const datasets = [{
    label: spec.ticker || 'Price', data: history, borderColor: pal.line, backgroundColor: pal.fill,
    fill: true, pointRadius: 0, borderWidth: 2, tension: spec.palette === 'pastel' ? 0.4 : 0.1,
  }];
  if (forecast.length) {
    datasets.push({
      label: 'AI outlook', data: forecast, borderColor: pal.forecast, borderWidth: 3,
      pointRadius: 0, fill: false, tension: 0.3,
    });
  }

  if (oldChart) oldChart.destroy();
  return new Chart(canvas, {
    type: 'line',
    data: { labels, datasets },
    options: {
      responsive: true, maintainAspectRatio: false, animation: { duration: 500 },
      interaction: { mode: 'index', intersect: false },
      plugins: { legend: { display: forecast.length > 0 && !spec.forecast_only } },
      scales: {
        x: { ticks: { maxTicksLimit: 8 }, grid: { display: false } },
        y: { min: spec.y_min ?? undefined, max: spec.y_max ?? undefined,
             ticks: { callback: (v) => `$${v}` } },
      },
    },
  });

}
