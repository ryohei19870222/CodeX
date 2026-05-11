# Threads投稿削除チェッカー（スマートフォン対応）

iPhone/Androidのブラウザで使える **モバイル向けWebアプリ** です。  
投稿削除された文面を貼り付けると、原因候補と改善策を要約します。

## 機能
- スマホ最適化UI（1カラム・大きめボタン）
- 原因候補の要約
- 対策提案
- 改善例（書き換えサンプル）
- PWAマニフェスト付き（ホーム画面追加の土台）

## 起動
```bash
pip install -r requirements.txt
python app.py
```

起動後 `http://localhost:8000` を開いてください。

## API
- `POST /api/analyze`
- body: `{ "text": "..." }`
