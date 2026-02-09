import streamlit as st
import pandas as pd
from openai import OpenAI
from streamlit_calendar import calendar
import datetime

# --- 설정 ---
st.set_page_config(page_title="AI 헬스 & 습관 트래커", layout="wide")

if 'health_history' not in st.session_state:
    st.session_state.health_history = []

# --- 사이드바 (API 및 사용자 정보) ---
with st.sidebar:
    st.header("🔑 설정")
    api_key = st.text_input("OpenAI API Key", type="password")
    st.divider()
    user_height = st.number_input("키 (cm)", value=175.0)
    target_weight = st.number_input("목표 체중 (kg)", value=70.0)

# --- 메인 레이아웃 ---
col_input, col_display = st.columns([1, 1.5])

with col_input:
    st.subheader("📝 오늘의 데이터 기록")
    
    with st.form("daily_form"):
        # 1. 습관 체크
        st.write("**[습관 체크]**")
        h1 = st.checkbox("💪 근력 운동 완료")
        h2 = st.checkbox("🥗 단백질 위주 식단")
        h3 = st.checkbox("💧 물 2L 이상")
        
        # 2. 헬스 지표 (인바디)
        st.write("**[신체 지표]**")
        weight = st.number_input("체중 (kg)", format="%.1f")
        muscle = st.number_input("골격근량 (kg)", format="%.1f")
        fat = st.number_input("체지방률 (%)", format="%.1f")
        
        submitted = st.form_submit_button("기록 저장 및 AI 분석")

    if submitted and api_key:
        client = OpenAI(api_key=api_key)
        
        # 데이터 요약
        habits_done = sum([h1, h2, h3])
        bmi = weight / ((user_height/100)**2)
        
        # AI 프롬프트 구성
        prompt = f"""
        당신은 전문 피트니스 분석가입니다. 아래 데이터를 분석해 일상 리포트를 작성하세요.
        - 사용자 키: {user_height}cm, 목표 체중: {target_weight}kg
        - 오늘 체중: {weight}kg (BMI: {bmi:.2f}), 골격근량: {muscle}kg, 체지방률: {fat}%
        - 완료한 습관: {habits_done}/3 (운동, 식단, 수분)
        
        출력 형식:
        1. 신체 상태 평가 (현재 BMI 및 인바디 수치 기반)
        2. 습관과 신체 데이터의 상관관계 분석
        3. 내일을 위한 원포인트 레슨
        """
        
        with st.spinner("AI 분석가가 데이터를 검토 중입니다..."):
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}]
            )
            report = response.choices[0].message.content
            
            # 달력 이벤트 추가
            st.session_state.health_history.append({
                "title": f"⚖️ {weight}kg / ✅{habits_done}개",
                "start": datetime.date.today().isoformat(),
                "backgroundColor": "#2ecc71" if habits_done == 3 else "#3498db"
            })
            
            st.success("기록 완료!")
            st.markdown(report)

with col_display:
    st.subheader("📅 주간 습관 & 체중 달력")
    
    # 달력 표시
    cal_options = {
        "initialView": "dayGridMonth",
        "headerToolbar": {"left": "prev,next", "center": "title", "right": ""},
        "height": "auto",
    }
    calendar(events=st.session_state.health_history, options=cal_options)

    # 신체 변화 차트 (최근 기록이 있을 때만)
    if st.session_state.health_history:
        st.divider()
        st.subheader("📈 변화 추이")
        # 실제 앱에서는 별도의 리스트에 weight 데이터를 담아 line_chart를 그릴 수 있습니다.
        st.info("데이터가 누적되면 이곳에 체중 및 근육량 변화 그래프가 표시됩니다.")
