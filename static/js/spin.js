// Spin Dashboard: asks /api/spin for a chart spec and draws it (static/js/spinchart.js).

let chart = null;
let mood = 'honest';

const $ = (id) => document.getElementById(id);

async function loadSpin(headline = '') {
  const params = new URLSearchParams({ ticker: $('ticker').value, mood });
  if (headline) params.set('headline', headline);
  const res = await fetch(`/api/spin?${params}`);
  const spec = await res.json();
  if (spec.error) { $('spin-headline').textContent = spec.error; return; }

  // if FinBERT picked the mood, light up that button
  mood = spec.mood;
  document.querySelectorAll('.mood').forEach((b) => b.classList.toggle('active', b.dataset.mood === mood));
  $('sentiment-readout').textContent = spec.sentiment
    ? `FinBERT read this as ${spec.sentiment.label} (${Math.round(spec.sentiment.score * 100)}%, via ${spec.sentiment.source}) → "${spec.mood_name}" mood`
    : '';

  render(spec);
}

function render(spec) {
  $('dashboard').className = `dashboard palette-${spec.palette}`;
  $('spin-headline').textContent = spec.headline;
  $('spin-subhead').textContent = spec.subhead;
  $('kpis').innerHTML = spec.kpis
    .map((k) => `<div class="kpi"><span>${k.label}</span><strong>${k.value}</strong></div>`)
    .join('');

  chart = drawSpinChart($('spin-chart'), spec, chart);

  // the honest part
  $('tricks-box').classList.toggle('hidden', spec.tricks.length === 0);
  $('tricks').innerHTML = spec.tricks.map((t) => `<li>${t}</li>`).join('');
  const t = spec.truth;
  let truth = `What actually happened: ${spec.ticker} went from $${t.start_price} (${t.start_date}) to $${t.end_price} (${t.end_date}), ${t.total_change_pct > 0 ? '+' : ''}${t.total_change_pct}% overall and ${t.last_month_change_pct > 0 ? '+' : ''}${t.last_month_change_pct}% in the last month.`;
  if (spec.model) {
    const naive = Math.max(spec.model.up_day_share, 1 - spec.model.up_day_share) * 100;
    truth += ` The "AI outlook" model gets next-day direction right ${(spec.model.direction_accuracy * 100).toFixed(1)}% of the time on held-out data, versus ${naive.toFixed(1)}% for always guessing the more common direction. Its test MSE is ${spec.model.test_mse} vs. ${spec.model.baseline_mse} for always predicting the average return (lower is better).`;
  }
  $('truth').textContent = truth;
}

document.querySelectorAll('.mood').forEach((btn) => {
  btn.addEventListener('click', () => { mood = btn.dataset.mood; $('headline').value = ''; loadSpin(); });
});
$('ticker').addEventListener('change', () => loadSpin());
$('headline-go').addEventListener('click', () => loadSpin($('headline').value.trim()));
// example headlines: fill the box and run
document.querySelectorAll('.headline-box .chip-btn').forEach((b) =>
  b.addEventListener('click', () => { $('headline').value = b.dataset.text; loadSpin(b.dataset.text); }));
$('headline').addEventListener('keydown', (e) => { if (e.key === 'Enter') loadSpin(e.target.value.trim()); });

loadSpin();
