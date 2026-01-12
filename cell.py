import streamlit as st
from datetime import datetime, timedelta
import math

st.set_page_config(page_title="Cell Seeding Scheduler", page_icon="🧪")
st.title("🧪 세포 배양 준비 스케줄러")

st.markdown("""
### 💡 계산 원리
1. **사용자 입력**: 실험일(Target Date)과 필요한 부피를 입력합니다.
2. **역산**: 실험 당일 밀도가 **최소 6.0 x 10^6/mL 이상**이 되도록 거꾸로 계산합니다.
3. **제한 사항**: 
    - Seeding 날의 밀도는 **0.15 ~ 0.5 x 10^6/mL** 사이여야 합니다.
    - Seeding 날짜는 **주말(토, 일)을 제외**합니다.
""")

st.divider()

# 1. 입력 구역
col1, col2 = st.columns(2)
with col1:
    target_vol_ml = st.number_input("실험에 필요한 부피 (mL)", min_value=1, value=1000, step=100)
with col2:
    target_date = st.date_input("세포 사용 예정일 (실험일)", value=datetime.now() + timedelta(days=3))

# 2. 고정 변수
growth_rate = 2.5
target_density = 6.0
seed_density_min = 0.15
seed_density_max = 0.5

st.subheader("🗓️ 추천 Seeding 일정")

found = False
# 실험일로부터 1일 전 ~ 7일 전까지 탐색
for d in range(1, 8):
    seed_date = target_date - timedelta(days=d)
    
    # 주말(토:5, 일:6) 제외
    if seed_date.weekday() >= 5:
        continue
        
    # d일 후의 밀도가 6.0이 되기 위해 필요한 seeding 밀도 역산
    # 공식: Seeding Density = Target Density / (Growth Rate ^ Days)
    required_seed_density = target_density / (growth_rate ** d)
    
    # 계산된 seeding 밀도가 사용자 범위(0.15~0.5) 안에 들어오는지 확인
    if seed_density_min <= required_seed_density <= seed_density_max:
        st.success(f"### [추천] {seed_date} ({seed_date.strftime('%A')})에 준비")
        
        # 예시 워크플로우 반영: 
        # 실험일 밀도가 딱 6.0이 되는 seeding 밀도보다 '더 안전한' 수치 제안
        actual_density_at_target = required_seed_density * (growth_rate ** d)
        
        col_res1, col_res2 = st.columns(2)
        with col_res1:
            st.metric("준비 시 밀도", f"{required_seed_density:.2f} x 10^6/mL")
            st.write(f"📍 **{target_vol_ml} mL**의 배지를 준비하세요.")
        with col_res2:
            st.metric("실험일 예상 밀도", f"{actual_density_at_target:.1f} x 10^6/mL")
            st.write(f"📍 실험일(D+{d})에 목표치 달성 가능")
            
        st.info(f"👉 **방법:** {seed_date}에 밀도 **{required_seed_density:.2f}**로 **{target_vol_ml}mL**를 만들어 놓으면, "
                f"{d}일 뒤인 {target_date}에 약 **{actual_density_at_target:.1f}** 밀도가 되어 실험(6.0 밀도)에 바로 쓰실 수 있습니다.")
        found = True
        break # 가장 효율적인(가장 늦은) 날짜 하나만 보여주고 종료

if not found:
    st.error("조건(밀도 0.15~0.5 및 주말 제외)을 만족하는 Seeding 날짜를 찾을 수 없습니다. 실험일을 조정해 보세요.")