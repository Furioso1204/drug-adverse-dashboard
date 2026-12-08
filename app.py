import os
import pandas as pd
import streamlit as st
import altair as alt

st.set_page_config(
    page_title="의약품 이상사례 보고 분석 대시보드",
    layout="wide"
)

# 기본 샘플 데이터
def get_sample_data() -> pd.DataFrame:
    rows = [
        (2019, 1, "오심", 18500, "경증~중등증"),
        (2019, 2, "어지러움", 15200, "경증~중등증"),
        (2019, 3, "두드러기", 12400, "중등증"),
        (2019, 4, "소양증", 9800, "경증"),
        (2019, 5, "두통", 8600, "경증"),
        (2020, 1, "오심", 21300, "경증~중등증"),
        (2020, 2, "어지러움", 17400, "경증~중등증"),
        (2020, 3, "두드러기", 14100, "중등증"),
        (2020, 4, "소양증", 11200, "경증"),
        (2020, 5, "두통", 9700, "경증"),
        (2021, 1, "근육통", 142000, "중등증"),
        (2021, 2, "발열", 128500, "중등증"),
        (2021, 3, "오심", 96400, "경증~중등증"),
        (2021, 4, "어지러움", 84200, "경증~중등증"),
        (2021, 5, "두드러기", 61500, "중등증"),
        (2022, 1, "오심", 24800, "경증~중등증"),
        (2022, 2, "어지러움", 19600, "경증~중등증"),
        (2022, 3, "두드러기", 16300, "중등증"),
        (2022, 4, "소양증", 12900, "경증"),
        (2022, 5, "두통", 10400, "경증"),
        (2023, 1, "오심", 26100, "경증~중등증"),
        (2023, 2, "어지러움", 20800, "경증~중등증"),
        (2023, 3, "두드러기", 17200, "중등증"),
        (2023, 4, "소양증", 13600, "경증"),
        (2023, 5, "두통", 11200, "경증"),
        (2024, 1, "오심", 27900, "경증~중등증"),
        (2024, 2, "어지러움", 22400, "경증~중등증"),
        (2024, 3, "두드러기", 18500, "중등증"),
        (2024, 4, "졸림", 15100, "경증"),
        (2024, 5, "소양증", 14200, "경증"),
        (2025, 1, "오심", 29500, "경증~중등증"),
        (2025, 2, "어지러움", 24100, "경증~중등증"),
        (2025, 3, "두드러기", 19800, "중등증"),
        (2025, 4, "졸림", 16800, "경증"),
        (2025, 5, "소양증", 15400, "경증"),
    ]
    return pd.DataFrame(rows, columns=["연도", "순위", "증상", "보고건수", "심각도"])

# 데이터 불러오기 로직
@st.cache_data
def load_data() -> pd.DataFrame:
    # 별도의 CSV 업로드나 병합 파일이 없다면 기본 샘플 데이터 사용
    if os.path.exists("merged.csv"):
        try:
            df = pd.read_csv("merged.csv")
            # 필수 컬럼 정리
            rename_map = {}
            for col in df.columns:
                c = str(col).strip()
                if "연도" in c: rename_map[col] = "연도"
                elif "순위" in c: rename_map[col] = "순위"
                elif "증상" in c: rename_map[col] = "증상"
                elif "건수" in c or "보고" in c: rename_map[col] = "보고건수"
            df = df.rename(columns=rename_map)
            
            df["연도"] = pd.to_numeric(df["연도"], errors="coerce")
            df["순위"] = pd.to_numeric(df["순위"], errors="coerce")
            df["보고건수"] = pd.to_numeric(df["보고건수"], errors="coerce")
            df = df.dropna(subset=["연도", "순위", "보고건수"])
            df["연도"] = df["연도"].astype(int)
            df["순위"] = df["순위"].astype(int)
            df["보고건수"] = df["보고건수"].astype(int)
            if "심각도" not in df.columns: 
                df["심각도"] = "미분류"
            return df
        except:
            return get_sample_data()
    return get_sample_data()

# 메인 로직
df = load_data()

st.title("의약품 이상사례 보고 분석 대시보드 (v2)")
st.caption("2019년 ~ 2025년 데이터 기반 트렌드 분석 도구")

# 사이드바 필터 설정
with st.sidebar:
    st.header("대시보드 필터")
    years = sorted(df["연도"].unique().tolist())
    symptoms = sorted(df["증상"].unique().tolist())
    
    selected_years = st.multiselect("연도 선택", options=years, default=years)
    selected_symptoms = st.multiselect("증상 선택", options=symptoms, default=symptoms)

# 데이터 필터링
filtered_df = df.copy()
if selected_years:
    filtered_df = filtered_df[filtered_df["연도"].isin(selected_years)]
if selected_symptoms:
    filtered_df = filtered_df[filtered_df["증상"].isin(selected_symptoms)]

# 메인 영역 출력
if filtered_df.empty:
    st.warning("필터 조건에 부합하는 데이터가 없습니다.")
else:
    # KPI 영역
    total_cnt = filtered_df["보고건수"].sum()
    unique_sym = filtered_df["증상"].nunique()
    
    c1, c2 = st.columns(2)
    c1.metric("총 이상사례 보고 건수", f"{total_cnt:,} 건")
    c2.metric("고유 보고 증상 수", f"{unique_sym} 개")
    
    st.divider()
    
    # 차트 영역
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("연도별 보고 추이")
        trend = filtered_df.groupby("연도", as_index=False)["보고건수"].sum()
        trend["연도"] = trend["연도"].astype(str)
        line_chart = alt.Chart(trend).mark_line(point=True).encode(
            x=alt.X("연도:N", title="연도"),
            y=alt.Y("보고건수:Q", title="총 보고건수"),
            tooltip=["연도", "보고건수"]
        ).properties(height=300)
        st.altair_chart(line_chart, use_container_width=True)
        
    with col_right:
        st.subheader("증상별 보고 빈도")
        sym_rank = filtered_df.groupby("증상", as_index=False)["보고건수"].sum().sort_values("보고건수", ascending=False).head(10)
        bar_chart = alt.Chart(sym_rank).mark_bar().encode(
            x=alt.X("보고건수:Q", title="보고건수"),
            y=alt.Y("증상:N", title="증상", sort="-x"),
            color=alt.value("#1f77b4")
        ).properties(height=300)
        st.altair_chart(bar_chart, use_container_width=True)

    st.divider()
    st.subheader("상세 데이터 조회")
    st.dataframe(filtered_df.sort_values(["연도", "순위"]), use_container_width=True, hide_index=True)
