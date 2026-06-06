import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
import datetime

# ページの基本設定
st.set_page_config(page_title="ニュース自動収集ツール", page_icon="🚀", layout="wide", initial_sidebar_state="expanded")

# ======== 高級感を出すフォントと、不要なメニューを隠す魔法のCSS ========
custom_css = """
<style>
/* Googleフォントの読み込み（高級感のある Noto Sans JP） */
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@300;400;500;700&display=swap');

/* 全体のフォントを適用 */
html, body, [class*="css"] {
    font-family: 'Noto Sans JP', sans-serif !important;
}

/* Streamlit特有のメニュー（Deployボタンなど）を完全に非表示にする */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
[data-testid="stAppDeployButton"] {display: none;}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# ======== カテゴリの定義 ========
CATEGORY_MAP_JP = {
    "経済 (Business)": "business",
    "IT・科学 (IT/Science)": "it",
    "国内 (Domestic)": "domestic",
    "国際 (World)": "world",
    "エンタメ (Entertainment)": "entertainment",
    "スポーツ (Sports)": "sports"
}

CATEGORY_MAP_EN = {
    "Business": "business",
    "IT / Science": "it",
    "Domestic": "domestic",
    "World": "world",
    "Entertainment": "entertainment",
    "Sports": "sports"
}

# ======== サイドバー（言語とカテゴリ） ========
with st.sidebar:
    lang = st.radio("🌐 言語設定 / Language", ["日本語", "English"])
    st.divider()
    
    if lang == "日本語":
        st.title("👨‍💻 ポートフォリオ")
        st.write("""
        **【自動化ツール デモンストレーション】**
        このWebアプリは、定型業務の自動化スキルの証明として作成しました。
        """)
        st.divider()
        # カテゴリ選択
        st.subheader("📂 取得カテゴリ設定")
        selected_cat_name = st.selectbox("ニュースのカテゴリを選んでください:", list(CATEGORY_MAP_JP.keys()))
        category_url_suffix = CATEGORY_MAP_JP[selected_cat_name]
        st.divider()
        st.caption("作成：どらひあ")
    else:
        st.title("👨‍💻 Portfolio")
        st.write("""
        **【Automation Tool Demonstration】**
        This web app demonstrates my skills in automating routine tasks.
        """)
        st.divider()
        # Category selection
        st.subheader("📂 Category Setting")
        selected_cat_name = st.selectbox("Select News Category:", list(CATEGORY_MAP_EN.keys()))
        category_url_suffix = CATEGORY_MAP_EN[selected_cat_name]
        st.divider()
        st.caption("Created by: Dorahia")

# ======== メイン画面 ========
if lang == "日本語":
    st.title("🚀 業界ニュース自動収集ツール")
    st.markdown("ボタンを押すと、指定したカテゴリの最新ニュースタイトルとURLをYahoo!から瞬時に取得します。")
    btn_text = f"🔄 「{selected_cat_name.split(' ')[0]}」の最新ニュースを収集する"
    loading_text = "インターネットからデータを収集・解析しています..."
    success_text = "✅ データの取得に成功しました！"
    summary_title = "### 📊 取得結果サマリー"
    metric1_label = "取得件数"
    metric2_label = "取得カテゴリ"
    metric3_label = "実行時刻"
    table_title = "### 📰 取得データ一覧"
    col_url_label = "記事のURL（クリックで開きます）"
    download_title = "### 📥 データの活用"
    download_info = "取得したデータはExcelで開いてすぐに業務で使えるよう、CSV形式でダウンロード可能です。"
    download_btn = "💾 CSV形式でダウンロード"
    error_no_article = "記事が見つかりませんでした。"
    error_msg = "エラーが発生しました:"
    display_cat = selected_cat_name.split(' ')[0]
else:
    st.title("🚀 Industry News Auto-Scraper")
    st.markdown("Click the button to instantly fetch the latest article titles and URLs from Yahoo! News.")
    btn_text = f"🔄 Auto-Fetch '{selected_cat_name.split(' ')[0]}' News"
    loading_text = "Fetching and analyzing data from the internet..."
    success_text = "✅ Data successfully retrieved!"
    summary_title = "### 📊 Results Summary"
    metric1_label = "Articles Found"
    metric2_label = "Category"
    metric3_label = "Time"
    table_title = "### 📰 Fetched Data"
    col_url_label = "Article URL (Click to open)"
    download_title = "### 📥 Data Utilization"
    download_info = "You can download the fetched data in CSV format, ready to be opened in Excel for immediate use."
    download_btn = "💾 Download as CSV"
    error_no_article = "No articles found."
    error_msg = "An error occurred:"
    display_cat = selected_cat_name.split(' ')[0]

# アクションエリア（ボタン）
st.write("") 
col1, col2 = st.columns([1, 2])
with col1:
    fetch_btn = st.button(btn_text, type="primary", use_container_width=True)

# ボタンが押された時の処理
if fetch_btn:
    with st.spinner(loading_text):
        url = f"https://news.yahoo.co.jp/categories/{category_url_suffix}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, "html.parser")
            
            articles = []
            for a_tag in soup.find_all("a", href=True):
                href = a_tag["href"]
                title = a_tag.text.strip()
                if ("news.yahoo.co.jp/pickup/" in href or "news.yahoo.co.jp/articles/" in href) and title:
                    if len(title) > 5:
                        if not any(article['URL'] == href for article in articles):
                            articles.append({
                                "タイトル" if lang == "日本語" else "Title": title,
                                "URL": href
                            })
                            
            if articles:
                st.success(success_text)
                
                # リッチなサマリー（メトリクス）表示
                st.markdown(summary_title)
                mcol1, mcol2, mcol3 = st.columns(3)
                mcol1.metric(metric1_label, f"{len(articles)} " + ("件" if lang == "日本語" else ""))
                mcol2.metric(metric2_label, display_cat)
                mcol3.metric(metric3_label, datetime.datetime.now().strftime("%H:%M:%S"))
                
                st.divider()
                
                # データフレームの表示
                st.markdown(table_title)
                df = pd.DataFrame(articles)
                st.dataframe(
                    df,
                    column_config={"URL": st.column_config.LinkColumn(col_url_label)},
                    hide_index=True,
                    use_container_width=True,
                    height=300
                )
                
                # ダウンロード機能
                st.markdown(download_title)
                st.info(download_info)
                csv_data = df.to_csv(index=False, encoding='utf-8-sig')
                st.download_button(
                    label=download_btn,
                    data=csv_data,
                    file_name=f'yahoo_news_{category_url_suffix}_{datetime.datetime.now().strftime("%Y%m%d")}.csv',
                    mime='text/csv',
                    type="primary"
                )
            else:
                st.warning(error_no_article)
                
        except Exception as e:
            st.error(f"{error_msg} {e}")
