import streamlit as st
import random
import matplotlib.pyplot as plt
from matplotlib import font_manager
import pandas as pd  # 데이터를 표 형태로 다루는 도구

# 화면에 보이는 결과 이름
RESULT_NAME = {"B": "뱅커", "P": "플레이어", "T": "타이"}
ROAD_NAME = {"B": "뱅", "P": "플"}


def apply_korean_font():
    """그래프에 한글이 깨지지 않도록 사용 가능한 한글 글꼴을 고릅니다."""
    candidates = [
        "Malgun Gothic",
        "AppleGothic",
        "NanumGothic",
        "Noto Sans CJK KR",
        "Noto Sans KR",
        "NanumBarunGothic",
    ]
    available = {font.name for font in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in available:
            plt.rcParams["font.family"] = name
            break
    plt.rcParams["axes.unicode_minus"] = False


apply_korean_font()

# Streamlit 기본 메뉴는 영어라서, 화면에 보이는 메뉴 글자를 한글로 바꿉니다.
KOREAN_MENU_SCRIPT = """
<script>
(() => {
  const exact = {
    "Deploy": "배포",
    "Stop": "중지",
    "System": "시스템",
    "Light": "밝게",
    "Dark": "어둡게",
    "Rerun": "다시 실행",
    "Auto rerun": "자동 다시 실행",
    "Clear cache": "캐시 지우기",
    "Print": "인쇄",
    "Record screen": "화면 녹화",
    "Skip to main content": "본문으로 건너뛰기",
    "Main menu": "주 메뉴",
    "Collapse sidebar": "사이드바 접기",
    "Expand sidebar": "사이드바 펼치기",
    "Settings": "설정",
    "Running...": "실행 중...",
    "Fullscreen": "전체 화면",
    "View fullscreen": "전체 화면으로 보기",
  };

  const translateValue = (value) => {
    if (!value) return value;
    const trimmed = value.trim();
    if (exact[trimmed]) return value.replace(trimmed, exact[trimmed]);
    if (trimmed.startsWith("Made with Streamlit")) {
      return value.replace("Made with Streamlit", "Streamlit으로 제작");
    }
    return value;
  };

  const translateNode = (root) => {
    if (!root) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    for (const node of nodes) {
      const next = translateValue(node.nodeValue);
      if (next !== node.nodeValue) node.nodeValue = next;
    }
    const elements = root.querySelectorAll ? root.querySelectorAll("[aria-label], [title]") : [];
    for (const el of elements) {
      for (const attr of ["aria-label", "title"]) {
        const current = el.getAttribute(attr);
        const next = translateValue(current);
        if (next !== current) el.setAttribute(attr, next);
      }
    }
  };

  const apply = () => {
    document.documentElement.lang = "ko";
    translateNode(document.body);
  };

  apply();
  if (!window.__koreanMenuObserver) {
    window.__koreanMenuObserver = new MutationObserver(apply);
    window.__koreanMenuObserver.observe(document.body, {
      childList: true,
      subtree: true,
      characterData: true,
    });
  }
})();
</script>
"""

st.set_page_config(page_title="AI 바카라 출목표", layout="wide")
st.html(KOREAN_MENU_SCRIPT, unsafe_allow_javascript=True)
st.title("🎰 AI 바카라 출목표 & 데이터 분석")

st.sidebar.header("설정")
num_games = st.sidebar.slider("생성할 판 수", 30, 100, 72)

if st.sidebar.button("새로운 슈 생성하기"):
    # 1. 데이터 생성
    results_raw = random.choices(["B", "P", "T"], weights=[45.8, 44.6, 9.6], k=num_games)

    # --- 추가 기능 1: 통계 표시 ---
    b_count = results_raw.count("B")
    p_count = results_raw.count("P")
    t_count = results_raw.count("T")

    # 웹 화면에 보기 좋게 3열로 수치 표시
    col1, col2, col3 = st.columns(3)
    col1.metric("뱅커", f"{b_count}회")
    col2.metric("플레이어", f"{p_count}회")
    col3.metric("타이", f"{t_count}회")
    st.write(f"**총 진행 판수:** {len(results_raw)}판")

    # 2. 본매 로직 (이전과 동일)
    x_coords, y_coords, colors, types = [], [], [], []
    curr_x, curr_y = 0, 0
    prev_res = None
    for res in results_raw:
        if res == "T":
            continue
        if prev_res is None:
            curr_x, curr_y = 0, 0
        elif res == prev_res:
            curr_y += 1
            if curr_y >= 6:
                curr_y = 5
                curr_x += 1
        else:
            curr_x += 1
            curr_y = 0
        x_coords.append(curr_x)
        y_coords.append(curr_y)
        colors.append("red" if res == "B" else "blue")
        types.append(res)
        prev_res = res

    # 3. 그래픽 출력
    fig, ax = plt.subplots(figsize=(10, 5))
    for i in range(len(x_coords)):
        circle = plt.Circle((x_coords[i], 5 - y_coords[i]), 0.4, color=colors[i], fill=False, linewidth=2)
        ax.add_patch(circle)
        ax.text(
            x_coords[i],
            5 - y_coords[i],
            ROAD_NAME[types[i]],
            color=colors[i],
            ha="center",
            va="center",
            fontweight="bold",
            fontsize=8,
        )
    ax.set_xlim(-1, max(x_coords) + 1 if x_coords else 10)
    ax.set_ylim(-1, 6)
    ax.grid(True, linestyle="--", alpha=0.3)
    ax.set_aspect("equal")
    ax.set_title("본매")
    ax.set_xlabel("열")
    ax.set_ylabel("행")
    st.pyplot(fig)
    st.caption("빨간 원: 뱅커 · 파란 원: 플레이어 · 타이는 본매에 표시하지 않습니다.")

    # --- 추가 기능 2: 엑셀(CSV) 다운로드 ---
    # 데이터를 표(DataFrame)로 만듭니다.
    df = pd.DataFrame({
        "회차": range(1, len(results_raw) + 1),
        "결과": [RESULT_NAME[res] for res in results_raw],
    })

    # CSV 형식으로 변환 (엑셀에서 한글이 깨지지 않도록 utf-8-sig 사용)
    csv = df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="📊 게임 결과 엑셀(CSV) 다운로드",
        data=csv,
        file_name="바카라_결과.csv",
        mime="text/csv",
    )
else:
    st.info("왼쪽 설정에서 판 수를 고른 뒤 **새로운 슈 생성하기**를 눌러 주세요.")
