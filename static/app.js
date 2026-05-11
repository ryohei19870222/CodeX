const account = {
  name: '脳筋AIゴリ（推定）',
  handle: '@noukin_aigori',
  profileUrl: 'https://x.com/noukin_aigori',
  themes: ['AI活用', '発信・副業', '実践ノウハウ共有'],
  tone: '熱量高め・行動促進型',
  proof: '投稿実績/反応数は要ログイン確認',
};

const comicFrames = [
  { title: '1話: 現場で時間がない…', body: '仕事は忙しい。AIを使いたいけど、何から始めればいいか分からない。' },
  { title: '2話: 脳筋AIゴリ登場', body: '難しい理論は抜き。今日から使えるAI活用法を、短く具体的に伝える。' },
  { title: '3話: 実践→結果', body: 'テンプレを真似して投稿・改善。小さな成果が出て、発信が継続できる。' },
  { title: '4話: 次の一歩', body: '無料特典を受け取り、実践テンプレートと伴走サポートへ進む。' },
];

const summaryEl = document.getElementById('account-summary');
const comicEl = document.getElementById('comic');
const xLink = document.getElementById('x-link');

xLink.href = account.profileUrl;
summaryEl.innerHTML = `
<li><strong>表示名:</strong> ${account.name}</li>
<li><strong>ハンドル:</strong> ${account.handle}</li>
<li><strong>想定テーマ:</strong> ${account.themes.join(' / ')}</li>
<li><strong>発信トーン:</strong> ${account.tone}</li>
<li><strong>実績情報:</strong> ${account.proof}</li>
`;

comicFrames.forEach((f) => {
  const div = document.createElement('article');
  div.className = 'frame';
  div.innerHTML = `<h3>${f.title}</h3><p>${f.body}</p>`;
  comicEl.appendChild(div);
});

if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/static/sw.js');
}
