import re
from dataclasses import dataclass
from typing import List, Tuple

import streamlit as st

try:
    import pytesseract
    from PIL import Image
    OCR_AVAILABLE = True
except Exception:
    OCR_AVAILABLE = False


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
        patterns=[r"follow\s*for\s*follow", r"拡散希望", r"無料プレゼント", r"連投", r"自動化", r"bot"],
        why="繰り返し投稿・誘導リンク・過剰なエンゲージメント誘導は、スパム判定されやすい。",
        actions=[
            "同一文面の連投を停止し、投稿間隔を空ける",
            "ハッシュタグは関連性の高い少数に絞る",
            "外部リンクは1つにして文脈を明示する",
        ],
        improve_examples=[
            "Before: 『今すぐフォロー＆拡散で当選！リンクはこちら』",
            "After: 『この資料は○○の学習メモです。補足記事はプロフィールのリンクから。質問歓迎です。』",
        ],
    ),
    PolicyRule(
        key="hate",
        label="ヘイト・嫌がらせ・暴力的表現",
        patterns=[r"死ね", r"消えろ", r"害悪", r"ぶっ殺", r"民族", r"差別"],
        why="個人/集団への攻撃的表現や脅迫は削除対象になりやすい。",
        actions=[
            "人ではなく行動・論点を批評する文に書き換える",
            "断定的・侮辱的語彙を削る",
            "引用時は批判目的を明確化し、煽り文脈を避ける",
        ],
        improve_examples=[
            "Before: 『あいつらは害悪。消えろ』",
            "After: 『この施策には反対です。理由はデータAとBに整合しないためです。』",
        ],
    ),
    PolicyRule(
        key="sexual",
        label="性的コンテンツ・ヌード",
        patterns=[r"nud[ei]", r"露出", r"性的", r"porn", r"成人向け"],
        why="露骨な性的表現やヌードは規約違反になりやすい。",
        actions=[
            "年齢制限が必要な表現を避ける",
            "教育・医療目的でも画像や語彙を中立化する",
            "サムネ/添付画像が誤認されないように差し替える",
        ],
        improve_examples=[
            "Before: 露骨な性的語彙を含む宣伝投稿",
            "After: 製品の機能説明を中心にした中立的な紹介文",
        ],
    ),
    PolicyRule(
        key="copyright",
        label="著作権・無断転載",
        patterns=[r"無断転載", r"映画本編", r"フル動画", r"リーク", r"download"],
        why="権利者の許可がない素材の再配布は削除されやすい。",
        actions=[
            "自作素材または利用許諾のある素材へ置換する",
            "引用は必要最小限＋出典明記",
            "DMCA/異議申立が必要なら記録を残して実施",
        ],
        improve_examples=[
            "Before: 『最新映画フル動画はこちら』",
            "After: 『作品レビュー（ネタバレなし）と公式サイト情報の紹介』",
        ],
    ),
    PolicyRule(
        key="misinfo",
        label="誤情報・詐欺的主張",
        patterns=[r"100%治る", r"絶対儲かる", r"裏技で稼げる", r"陰謀"],
        why="健康・金融などで根拠のない断定表現は制限対象になりやすい。",
        actions=[
            "断定表現を避け、出典を付ける",
            "体験談は個人差があると明記",
            "金銭勧誘はリスク説明を併記",
        ],
        improve_examples=[
            "Before: 『これで絶対に儲かる』",
            "After: 『過去データでは上昇局面もありましたが、損失リスクがあります。』",
        ],
    ),
]


def analyze_text(text: str) -> Tuple[List[PolicyRule], List[str]]:
    hits = []
    matched = []
    for rule in RULES:
        for p in rule.patterns:
            if re.search(p, text, flags=re.IGNORECASE):
                hits.append(rule)
                matched.append(p)
                break
    return hits, matched


def generate_summary(text: str, hits: List[PolicyRule]) -> str:
    if not hits:
        return (
            "明確な違反パターンは検出されませんでした。"
            "ただし Threads では文脈・画像・通報状況で判定が変わるため、"
            "Account Status とサポート受信箱で理由確認・異議申し立てを行ってください。"
        )
    labels = "、".join([h.label for h in hits])
    return f"削除理由の候補は **{labels}** です。投稿文の語彙と誘導表現を修正すると再発防止につながります。"


st.set_page_config(page_title="Threads削除原因チェッカー", layout="wide")
st.title("Threads 投稿削除の原因・対策サマライザー")
st.caption("テキスト貼り付け or スクショOCRで、削除理由の候補と改善例を要約します。")

source = st.radio("入力方法", ["テキストを貼り付け", "スクショをアップロード"], horizontal=True)
input_text = ""

if source == "テキストを貼り付け":
    input_text = st.text_area("削除された投稿文 / 通知文", height=220, placeholder="ここに貼り付け")
else:
    file = st.file_uploader("スクショ画像（PNG/JPG）", type=["png", "jpg", "jpeg"])
    if file is not None:
        if not OCR_AVAILABLE:
            st.error("OCR機能が未インストールです。`pytesseract` と `tesseract-ocr` を導入してください。")
        else:
            image = Image.open(file)
            st.image(image, caption="アップロード画像", use_container_width=True)
            input_text = pytesseract.image_to_string(image, lang="jpn+eng")
            st.text_area("OCR抽出テキスト", input_text, height=220)

if st.button("原因と対策を分析"):
    if not input_text.strip():
        st.warning("分析対象のテキストを入力してください。")
    else:
        hits, matched = analyze_text(input_text)
        st.subheader("要約")
        st.write(generate_summary(input_text, hits))

        st.subheader("推定される原因")
        if not hits:
            st.write("- 該当なし（要手動確認）")
        else:
            for h in hits:
                st.markdown(f"- **{h.label}**: {h.why}")

        st.subheader("対策")
        if hits:
            for h in hits:
                st.markdown(f"**{h.label} の対策**")
                for a in h.actions:
                    st.markdown(f"- {a}")

        st.subheader("改善例（書き換えサンプル）")
        if hits:
            for h in hits:
                st.markdown(f"**{h.label}**")
                for ex in h.improve_examples:
                    st.markdown(f"- {ex}")

        st.divider()
        st.caption(
            "参考: Meta/Instagramヘルプの Account Status・Community Guidelines・報告/異議申し立て導線に基づき、"
            "削除理由の典型パターンを整理しています。最終判断はMetaの審査結果に従います。"
        )
