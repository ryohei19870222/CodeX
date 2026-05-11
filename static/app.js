const input = document.getElementById('input');
const analyzeBtn = document.getElementById('analyze');
const result = document.getElementById('result');
const summaryEl = document.getElementById('summary');
const causesEl = document.getElementById('causes');
const noteEl = document.getElementById('note');

analyzeBtn.addEventListener('click', async () => {
  const text = input.value.trim();
  if (!text) return alert('テキストを入力してください');

  const res = await fetch('/api/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text })
  });
  const data = await res.json();
  if (!res.ok) return alert(data.error || '分析に失敗しました');

  summaryEl.textContent = data.summary;
  causesEl.innerHTML = '';
  if (!data.causes.length) {
    causesEl.innerHTML = '<p>該当なし（手動確認を推奨）</p>';
  } else {
    data.causes.forEach((c) => {
      const div = document.createElement('div');
      div.className = 'card';
      div.innerHTML = `<h3>${c.label}</h3><p>${c.why}</p>
      <strong>対策</strong><ul>${c.actions.map(a=>`<li>${a}</li>`).join('')}</ul>
      <strong>改善例</strong><ul>${c.examples.map(e=>`<li>${e}</li>`).join('')}</ul>`;
      causesEl.appendChild(div);
    });
  }
  noteEl.textContent = data.note;
  result.classList.remove('hidden');
});

if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/static/sw.js');
}
