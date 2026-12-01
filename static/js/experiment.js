// Would you buy it?: draws the assigned chart, sends the two answers, then reveals the mood.

const $ = (id) => document.getElementById(id);
const spec = JSON.parse($('exp-spec').textContent);
drawSpinChart($('exp-chart'), spec, null);

$('exp-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const res = await fetch('/api/experiment/answer', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ buy: form.get('buy'), perceived: form.get('perceived') }),
  });
  const r = await res.json();
  if (r.error) { $('exp-error').textContent = r.error; return; }

  e.target.classList.add('hidden');
  const t = r.truth;
  const sign = (x) => (x > 0 ? '+' : '');
  $('reveal-title').textContent = `You saw the "${r.mood_name}" version.`;
  $('reveal-body').textContent = `The stock was ${r.ticker}. Over the full period it went from $${t.start_price} to $${t.end_price} (${sign(t.total_change_pct)}${t.total_change_pct}%), and ${sign(t.last_month_change_pct)}${t.last_month_change_pct}% in the last month.`
    + (r.tricks.length ? ' Tricks on your chart:' : ' Your chart had no tricks on it.');
  $('reveal-tricks').innerHTML = r.tricks.map((x) => `<li>${x}</li>`).join('');
  $('reveal').classList.remove('hidden');
  $('reveal').scrollIntoView({ behavior: 'smooth' });
});
