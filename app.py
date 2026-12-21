import streamlit as st
from google import genai
from PIL import Image
import os

# スマホで見やすい画面設定
st.set_page_config(page_title="数学弱点分析AI", layout="centered")
st.title("📐 数学テスト弱点分析＆類題AI")
st.caption("問題と答案をアップすると、4つの項目を整理して出力します。")

# APIキーの読み込み
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    st.error("APIキーが設定されていません。")
    st.stop()

client = genai.Client(api_key=api_key)

# AIの出力を5つのパーツ（見出し＋4項目）に分割させる指示
SYSTEM_PROMPT = """
あなたは優秀な高校数学の先生です。アップロードされた数学の問題と生徒の答案画像から、以下の5つのパーツに分けて出力してください。
各パーツの間には必ず「===SECTION===」という区切り文字だけを1行入れてください（余計な挨拶や番号見出しは不要です）。
数式はすべてLaTeX形式（インラインは $...$ 、ブロックは $$...$$ ）で記述してください。

【パーツ0：1行サマリー】
「大問番号：単元名（ミスの種類）」の形式で1行だけ出力する（例：大問2(2)：指数・対数関数（符号ミス））

===SECTION===

【パーツ1：どこで間違えたか・原因分析】
・**間違い箇所**: どの大問・小問か（または空欄か）
・**該当単元**: 高校数学の単元名
・**つまずきの原因**: 計算ミス、公式の適用ミス、立式ミスなどの具体的な原因分析

===SECTION===

【パーツ2：省略なしの完全解説】
省略なしの**全ての途中式**を含めた詳しい解説。なぜその式変形になるのかも一言添える。

===SECTION===

【パーツ3：類題の問題文】
間違えた問題と同じ単元・同じ難易度の類題を1問だけ作成する（※ここではまだ答えを書かないこと）。

===SECTION===

【パーツ4：類題の解答と途中式】
パーツ3の類題について、省略なしの**全ての途中式**と最終的な答えを示す。
"""

# 画像アップロード
uploaded_files = st.file_uploader(
    "問題と答案の画像を選択（複数枚OK）",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True
)

if uploaded_files:
    images = [Image.open(file) for file in uploaded_files]
    with st.expander("📷 アップロードした画像を確認する", expanded=False):
        for i, img in enumerate(images):
            st.image(img, caption=f"画像 {i+1}", use_container_width=True)

    if st.button("分析と類題作成を開始する", type="primary", use_container_width=True):
        with st.spinner("AIが答案を分析して解説と類題を作成中です..."):
            try:
                contents = [SYSTEM_PROMPT] + images
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=contents,
                )
                
                # AIの返答を区切り文字で分割
                parts = response.text.split("===SECTION===")
                
                if len(parts) >= 5:
                    st.markdown("---")
                    # 一番上に1行サマリーを目立つ枠で表示
                    st.info(f"📌 **{parts[0].strip()}**")
                    
                    # 4つのアコーディオン（1つ目だけ最初から開いた状態）
                    with st.expander("1. どこで間違えたか・原因分析", expanded=True):
                        st.markdown(parts[1].strip())
                        
                    with st.expander("2. 省略なしの完全解説を見る", expanded=False):
                        st.markdown(parts[2].strip())
                        
                    with st.expander("3. 類題に挑戦する（問題文のみ）", expanded=False):
                        st.markdown(parts[3].strip())
                        
                    with st.expander("4. 類題の解答と途中式を見る", expanded=False):
                        st.markdown(parts[4].strip())
                else:
                    # 万が一分割がうまくいかなかった場合はそのまま表示
                    st.markdown(response.text)
                    
            except Exception as e:
                st.error(f"エラーが発生しました: {e}")
