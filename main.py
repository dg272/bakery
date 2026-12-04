import streamlit as st
import pandas as pd
import random
from datetime import date, timedelta

# 페이지 기본 설정
st.set_page_config(page_title="뚜레쥬르 마스터 도감", page_icon="🥖", layout="centered")

# 데이터 불러오기
@st.cache_data
def load_data():
    return pd.read_csv("bread_data.csv")

try:
    df = load_data()
except FileNotFoundError:
    st.error("bread_data.csv 파일이 main.py와 같은 폴더에 있는지 확인해 주세요!")
    st.stop()

st.title("🥖 뚜레쥬르 빵 도감 & 암기 마스터")

# 3개의 탭으로 기능 분리
tab1, tab2, tab3 = st.tabs(["📖 빵 도감", "🧠 빵 이름 맞추기 퀴즈", "📅 유통기한 계산"])

# ==========================================
# 탭 1: 빵 도감 (검색 및 카테고리 필터)
# ==========================================
with tab1:
    st.subheader("🔍 빵 찾아보기")
    col1, col2 = st.columns([1, 2])
    with col1:
        categories = ["전체"] + list(df["카테고리"].unique())
        selected_cat = st.selectbox("카테고리", categories)
    with col2:
        search_query = st.text_input("빵 이름 또는 특징 검색", placeholder="예: 소금, 생크림...")

    filtered_df = df.copy()
    if selected_cat != "전체":
        filtered_df = filtered_df[filtered_df["카테고리"] == selected_cat]
    if search_query:
        filtered_df = filtered_df[
            filtered_df["이름"].str.contains(search_query, case=False, na=False) |
            filtered_df["특징"].str.contains(search_query, case=False, na=False)
        ]

    st.write(f"총 **{len(filtered_df)}개**의 빵이 검색되었습니다.")
    st.divider()

    # 카드 형태로 빵 정보 출력
    for _, row in filtered_df.iterrows():
        with st.container(border=True):
            c_img, c_info = st.columns([1, 2])
            with c_img:
                st.image(row["이미지경로"], use_container_width=True)
            with c_info:
                st.markdown(f"### {row['이름']} `{row['카테고리']}`")
                st.write(row["특징"])
                st.caption(f"💰 가격: {row['가격']:,}원 | ⏳ 유통기한: 입고일 +{row['유통기한(일)']}일")

# ==========================================
# 탭 2: 빵 이름 외우기 퀴즈
# ==========================================
with tab2:
    st.subheader("🧠 사진과 특징을 보고 빵 이름 맞추기")
    
    if "quiz_idx" not in st.session_state:
        st.session_state.quiz_idx = random.randint(0, len(df) - 1)
        st.session_state.show_answer = False

    quiz_item = df.iloc[st.session_state.quiz_idx]

    with st.container(border=True):
        st.image(quiz_item["이미지경로"], use_container_width=True)
        st.info(f"💡 **힌트 (특징):** {quiz_item['특징']}")
        st.caption(f"카테고리: {quiz_item['카테고리']} | 가격: {quiz_item['가격']:,}원")

    user_guess = st.text_input("이 빵의 이름은 무엇일까요?", key="guess_input")
    
    b1, b2, b3 = st.columns(3)
    with b1:
        if st.button("정답 확인", use_container_width=True, type="primary"):
            clean_guess = user_guess.replace(" ", "")
            clean_answer = quiz_item["이름"].replace(" ", "")
            if clean_guess == clean_answer:
                st.balloons()
                st.success(f"🎉 정답입니다! **[{quiz_item['이름']}]**")
            else:
                st.error("아쉬워요! 다시 생각해 보거나 정답 보기를 눌러보세요.")
    with b2:
        if st.button("정답 보기", use_container_width=True):
            st.session_state.show_answer = True
    with b3:
        if st.button("다음 문제 ➡️", use_container_width=True):
            st.session_state.quiz_idx = random.randint(0, len(df) - 1)
            st.session_state.show_answer = False
            st.rerun()

    if st.session_state.show_answer:
        st.warning(f"정답은 **{quiz_item['이름']}** 입니다!")

# ==========================================
# 탭 3: 간단한 유통기한 계산기
# ==========================================
with tab3:
    st.subheader("📅 도감 기반 유통기한 자동 계산")
    selected_bread = st.selectbox("입고된 빵을 선택하세요", df["이름"])
    in_date = st.date_input("입고 날짜", value=date.today())
    
    bread_info = df[df["이름"] == selected_bread].iloc[0]
    exp_days = int(bread_info["유통기한(일)"])
    exp_date = in_date + timedelta(days=exp_days)
    
    st.success(f"**{selected_bread}** (기한 +{exp_days}일) ➡️ **{exp_date.strftime('%Y-%m-%d')}** 까지 판매 가능")
