from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from typing import List

from flask import Flask, jsonify, render_template, request


@dataclass
class PolicyRule:
    key: str
    label: str
    patterns: List[str]
    why: str
    actions: List[str]
    improve_examples: List[str]


RULES = [
    PolicyRule(
        key="spam",
        label="スパム・不自然な拡散",
        patterns=[r"follow\\s*for\\s*follow", r"拡散希望", r"無料プレゼント", r"連投", r"自動化", r"bot"],
        why="繰り返し投稿・誘導リンク・過剰なエンゲージメント誘導は、スパム判定されやすい。",
        actions=["同一文面の連投を停止", "ハッシュタグは関連性の高い少数に", "外部リンクは1つにして文脈を明示"],
        improve_examples=[
            "Before: 今すぐフォロー＆拡散で当選！",
            "After: 学習メモを共有します。補足はプロフィールリンクにまとめています。",
        ],
    ),
    PolicyRule(
        key="hate",
        label="ヘイト・嫌がらせ",
        patterns=[r"死ね", r"消えろ", r"害悪", r"ぶっ殺", r"差別"],
        why="個人/集団への攻撃的表現や脅迫は削除対象になりやすい。",
        actions=["人ではなく論点を批評", "侮辱語を削除", "感情的な断定を避ける"],
        improve_examples=[
            "Before: あいつらは害悪。消えろ",
            "After: この施策には反対です。理由はデータAとBに整合しないためです。",
        ],
    ),
    PolicyRule(
        key="sexual",
        label="性的コンテンツ",
        patterns=[r"nud[ei]", r"露出", r"性的", r"porn", r"成人向け"],
        why="露骨な性的表現やヌードは規約違反になりやすい。",
        actions=["露骨な語彙を避ける", "画像の文脈説明を追加", "一般向け表現に修正"],
        improve_examples=["Before: 露骨な性的語彙で宣伝", "After: 製品機能を中立的に説明"],
    ),
    PolicyRule(
        key="copyright",
        label="著作権・無断転載",
        patterns=[r"無断転載", r"映画本編", r"フル動画", r"リーク", r"download"],
        why="権利者の許可がない素材の再配布は削除されやすい。",
        actions=["許諾素材へ置換", "引用は必要最小限＋出典", "権利関係の証跡を保持"],
        improve_examples=["Before: 最新映画フル動画はこちら", "After: 作品レビューと公式サイト案内"],
    ),
    PolicyRule(
        key="misinfo",
        label="誤情報・詐欺的主張",
        patterns=[r"100%治る", r"絶対儲かる", r"裏技で稼げる", r"陰謀"],
        why="健康・金融などで根拠のない断定表現は制限対象になりやすい。",
        actions=["断定表現を避ける", "出典を記載", "リスク説明を併記"],
        improve_examples=["Before: これで絶対に儲かる", "After: 損失リスクがあり結果は保証されません"],
    ),
]


def analyze_text(text: str):
    hits = []
    for rule in RULES:
        if any(re.search(p, text, flags=re.IGNORECASE) for p in rule.patterns):
            hits.append(rule)
    return hits


def build_summary(hits: List[PolicyRule]) -> str:
    if not hits:
        return "明確な違反パターンは検出されませんでした。Account Statusで理由確認と異議申し立てを行ってください。"
    return f"削除理由候補: {'、'.join(h.label for h in hits)}。語彙と誘導表現の見直しで再発防止が期待できます。"


app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.post("/api/analyze")
def analyze():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "text is required"}), 400

    hits = analyze_text(text)
    return jsonify(
        {
            "summary": build_summary(hits),
            "causes": [
                {
                    "label": h.label,
                    "why": h.why,
                    "actions": h.actions,
                    "examples": h.improve_examples,
                }
                for h in hits
            ],
            "note": "最終判断はMeta/Threadsの審査に依存します。",
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
