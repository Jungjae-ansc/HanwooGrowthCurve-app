import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import os
import urllib.request

# ==============================================================================
# 1. 폰트 설정 (한글 깨짐 방지)
# ==============================================================================
font_path = 'NanumGothic.ttf'
if not os.path.exists(font_path):
    urllib.request.urlretrieve('https://raw.githubusercontent.com/google/fonts/main/ofl/nanumgothic/NanumGothic-Regular.ttf', font_path)
fm.fontManager.addfont(font_path)
plt.rc('font', family=fm.FontProperties(fname=font_path).get_name())
plt.rcParams['axes.unicode_minus'] = False

# ==============================================================================
# 2. UI 레이아웃 설정
# ==============================================================================
st.set_page_config(page_title="한우 성장 곡선 시뮬레이터", layout="wide")
st.title("📈 한우 Gompertz 성장 곡선 시뮬레이터")
st.markdown("발표용 인터랙티브 예측 앱입니다. 좌측의 파라미터를 조절하여 실시간으로 변화를 확인하세요.")

# ==============================================================================
# 3. 사이드바 (사용자가 입력할 파라미터)
# ==============================================================================
st.sidebar.header("⚙️ 파라미터 조절")
A = st.sidebar.number_input("A (성숙체중, kg)", value=827.85, step=10.0)
b = st.sidebar.number_input("b (초기 상수)", value=2.9111, step=0.1)
k = st.sidebar.number_input("k (성장률)", value=0.00355, step=0.0001, format="%.5f")
ratio = st.sidebar.number_input("Scale Ratio (개체 척도 비율)", value=0.931, step=0.01)

st.sidebar.markdown("---")
target_age = st.sidebar.slider("목표 예측 일령 (Days)", min_value=0, max_value=1000, value=730, step=10)

# ==============================================================================
# 4. Gompertz 수식 계산
# ==============================================================================
def gompertz(t, A, b, k, ratio):
    return A * np.exp(-b * np.exp(-k * t)) * ratio

predicted_weight = gompertz(target_age, A, b, k, ratio)

# ==============================================================================
# 5. 핵심 결과 표시 (큰 글씨)
# ==============================================================================
st.metric(label=f"🎯 {target_age}일령 (약 {target_age//30}개월) 예측 체중", value=f"{predicted_weight:.1f} kg")

# ==============================================================================
# 6. 실시간 그래프 그리기
# ==============================================================================
t_range = np.linspace(0, 1000, 300)
w_range = gompertz(t_range, A, b, k, ratio)

fig, ax = plt.subplots(figsize=(12, 6))
# 메인 곡선
ax.plot(t_range, w_range, 'b-', lw=3, label='예측 성장 곡선')

# 타겟팅된 일령의 빨간 점
ax.plot(target_age, predicted_weight, 'ro', markersize=12, label='타겟 예측점')

# 예측 체중 텍스트 말풍선
ax.annotate(f'{predicted_weight:.1f} kg', 
            xy=(target_age, predicted_weight), 
            xytext=(target_age - 60, predicted_weight + 60),
            fontsize=14, fontweight='bold', color='red',
            arrowprops=dict(facecolor='red', shrink=0.05, width=2, headwidth=8))

ax.set_title("Gompertz 기반 실시간 체중 예측 시뮬레이션", fontsize=18, fontweight='bold', pad=15)
ax.set_xlabel('일령 (Days)', fontsize=14)
ax.set_ylabel('체중 (kg)', fontsize=14)
ax.set_xlim(0, 1000)
ax.set_ylim(0, max(A * ratio + 100, 1100))
ax.grid(True, linestyle='--', alpha=0.6)
ax.legend(fontsize=12, loc='lower right')

# Streamlit에 그래프 렌더링
st.pyplot(fig)