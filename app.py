import streamlit as st
from google import genai
from google.genai import types
from PIL import Image
import os

# 画面のタイトル設定（スマホで見やすいレイアウト）
st.set_page_config(page_title="数学弱点分析AI", layout="centered")
st.title("📐 数学テスト弱点分析＆類題AI")
st.write("問題用紙と答案の写真をアップロードすると、弱点分析・途中式付きの解説・類題を自動で作成します。")

# APIキーの読み込み（Secretsファイルがなくてもエラーにならない書き方）
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    st.error("APIキーが設定されていません。")
    st.stop()
client = genai.Client(api_key=api_key)

# AIにあらかじめ指示しておくルール（毎回入力しなくて済むように固定）
SYSTEM_PROMPT = """
あなたは優秀な高校数学の先生です。アップロードされた数学の問題と生徒の答案画像から、以下の4点を必ず出力してください。
数式はすべてLaTeX形式（インラインは $...$ 、ブロックは $$...$$ ）で記述し、読みやすく整理してください。

1. **間違いの特定**: どの大問・小問で間違えているか（または空欄か）を特定する。
2. **単元と原因の分析**: 該当する高校数学の単元名（例：数学IIの指数・対数関数など）と、つまずいている具体的な原因（計算ミス、公式の適用ミス、立式ミスなど）を分析する。
3. **完全な解説**: 省略なしの**全ての途中式**を含めた詳しい解説を作成する。なぜその式変形になるのかも一言添える。
4. **類題と解答**: 間違えた問題と同じ単元・同じ難易度の類題を1問作成し、その問題についても省略なしの**全ての途中式**付きで解答を示す。
"""

# スマホのカメラやアルバムから画像を選ぶボタン
uploaded_files = st.file_uploader(
    "問題と答案の画像を選択（複数枚OK）",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True
)

if uploaded_files:
    images = [Image.open(file) for file in uploaded_files]
    for i, img in enumerate(images):
        st.image(img, caption=f"アップロードされた画像 {i+1}", width=250)


    if st.button("分析と類題作成を開始する", type="primary", use_container_width=True):
        with st.spinner("AIが答案を分析して解説と類題を作成中です..."):
            try:
                contents = [SYSTEM_PROMPT] + images
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=contents,
                )
                st.markdown("---")
                st.markdown(response.text)
            except Exception as e:
                st.error(f"エラーが発生しました: {e}")
