import random
import time
import streamlit as st

st.set_page_config(
    page_title="종로 롤파크: 멘탈 타워 버티기",
    page_icon="🧠",
    layout="centered",
)

MAX_HP = 3
FAKE_START_FLOOR = 3
QUIZ_START_FLOOR = 5

st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top, #152038 0%, #0B0F17 65%);
    }
    .stage-banner {
        background: linear-gradient(135deg, rgba(0, 229, 255, 0.12), rgba(255, 70, 85, 0.10));
        border: 1px solid rgba(0, 229, 255, 0.35);
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 14px;
    }
    .story-box {
        background: rgba(20, 27, 41, 0.9);
        border-left: 4px solid #00E5FF;
        border-radius: 12px;
        padding: 16px 18px;
        margin-bottom: 14px;
        line-height: 1.65;
        color: #E2E8F0;
    }
    .signal-real {
        background: rgba(16, 185, 129, 0.14);
        border: 2px solid #10B981;
        border-radius: 14px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 0 18px rgba(16, 185, 129, 0.18);
        margin-bottom: 14px;
    }
    .signal-fake {
        background: rgba(239, 68, 68, 0.16);
        border: 2px solid #EF4444;
        border-radius: 14px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 0 20px rgba(239, 68, 68, 0.24);
        margin-bottom: 14px;
    }
    .quiz-card {
        background: #141B29;
        border-left: 4px solid #F59E0B;
        border-radius: 10px;
        padding: 14px 16px;
        margin: 12px 0 10px 0;
    }
    .tower-box {
        background: rgba(20, 27, 41, 0.85);
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 12px;
        padding: 12px 16px;
        margin-bottom: 12px;
    }
    div.stButton > button {
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 0.65rem 1rem !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
        transition: transform 0.12s ease, box-shadow 0.12s ease !important;
    }
    div.stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 18px rgba(0, 229, 255, 0.18);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def create_challenge(floor: int) -> dict:
    sig_type = "REAL" if floor < FAKE_START_FLOOR else random.choice(["REAL", "REAL", "FAKE"])

    quiz = None
    if floor >= QUIZ_START_FLOOR:
        a = random.randint(1, 5)
        b = random.randint(1, 5)
        ans = a + b
        wrong = max(1, ans + random.choice([-2, -1, 1, 2]))
        if wrong == ans:
            wrong = ans + 1
        choices = [ans, wrong]
        random.shuffle(choices)
        quiz = {
            "question": f"{a} + {b} = ?",
            "answer": ans,
            "choices": choices,
        }

    return {
        "type": sig_type,
        "quiz": quiz,
    }


def reset_game(start_playing: bool = False) -> None:
    st.session_state.phase = "play" if start_playing else "intro"
    st.session_state.floor = 1
    st.session_state.hp = MAX_HP
    st.session_state.arousal = 30
    st.session_state.round_id = 1
    st.session_state.start_time = time.perf_counter()
    st.session_state.reaction_times = []
    st.session_state.fake_hits = 0
    st.session_state.quiz_fails = 0
    st.session_state.last_msg = ""
    st.session_state.challenge = create_challenge(1)


def advance_round() -> None:
    st.session_state.round_id += 1
    st.session_state.challenge = create_challenge(st.session_state.floor)
    st.session_state.start_time = time.perf_counter()


def submit_action(action: str) -> None:
    elapsed_ms = max(1, round((time.perf_counter() - st.session_state.start_time) * 1000))
    ch = st.session_state.challenge

    signal_ok = (ch["type"] == "REAL" and action == "CLICK") or (
        ch["type"] == "FAKE" and action == "PASS"
    )

    quiz_ok = True
    if ch["quiz"] is not None:
        radio_key = f"quiz_radio_{st.session_state.round_id}"
        chosen_val = st.session_state.get(radio_key, ch["quiz"]["choices"][0])
        quiz_ok = chosen_val == ch["quiz"]["answer"]

    if signal_ok and quiz_ok:
        st.session_state.reaction_times.append(elapsed_ms)
        cleared_floor = st.session_state.floor
        st.session_state.floor += 1
        st.session_state.arousal = min(100, st.session_state.arousal + 10)
        st.session_state.last_msg = f"✅ {cleared_floor}층 돌파! ({elapsed_ms}ms)"
    else:
        st.session_state.hp = max(0, st.session_state.hp - 1)
        st.session_state.arousal = min(100, st.session_state.arousal + 20)
        if ch["type"] == "FAKE" and action == "CLICK":
            st.session_state.fake_hits += 1
            st.session_state.last_msg = "💥 가짜 신호(페이크)에 손이 먼저 나갔습니다! (억제 통제 실패)"
        elif not quiz_ok:
            st.session_state.quiz_fails += 1
            st.session_state.last_msg = "💥 신호 판단과 계산을 함께 놓쳤습니다! (멀티태스킹 과부하)"
        else:
            st.session_state.last_msg = "💥 진짜 신호를 놓쳤습니다! (선택적 주의 분산)"

    if st.session_state.hp <= 0:
        st.session_state.phase = "gameover"
    else:
        advance_round()


if "phase" not in st.session_state:
    reset_game(start_playing=False)

# --- 사이드바: 실시간 뇌·신경 모니터 ---
with st.sidebar:
    st.markdown("### 🧠 무대 위 뇌 모니터")
    st.metric("현재 타워 층수", f"{st.session_state.floor} 층")
    brake_blocks = "🟩" * st.session_state.hp + "⬛" * (MAX_HP - st.session_state.hp)
    st.markdown(f"**전두엽 브레이크:** {brake_blocks}")
    st.markdown(f"**교감신경 각성도:** `{st.session_state.arousal}%`")
    st.progress(st.session_state.arousal / 100)
    st.divider()
    st.caption(
        f"- {FAKE_START_FLOOR}층부터 가짜 신호(억제 통제) 등장\n"
        f"- {QUIZ_START_FLOOR}층부터 동시 계산(멀티태스킹) 추가"
    )

# --- 1. 인트로(스토리 + 규칙) ---
if st.session_state.phase == "intro":
    st.markdown(
        """
        <div class="stage-banner">
            <div style="font-size: 0.85rem; color: #00E5FF; font-weight: 700; letter-spacing: 0.06em;">
                JONGNO LOL PARK · MAIN STAGE BRIEFING
            </div>
            <h1 style="margin: 6px 0 8px 0;">🏟️ 멘탈 타워 버티기</h1>
            <p style="margin: 0; color: #CBD5E1; line-height: 1.55;">
                중요한 경기 막판, 종로 롤파크 무대 위에서 버티는 <strong>멘탈 타워</strong> 생존 테스트
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="story-box">
            <div style="font-size: 0.82rem; color: #38BDF8; font-weight: 700; margin-bottom: 6px;">
                STAGE STORY
            </div>
            <p style="margin: 0 0 10px 0;">
                대형 스크린이 켜지고 관중석의 함성이 밀려옵니다. 헤드셋을 쓰는 순간 심장이 빨라지며
                <strong>교감신경</strong>이 깨어나고, 화면에는 미니맵과 스킬, 상대 움직임이 한꺼번에 쏟아집니다.
            </p>
            <p style="margin: 0 0 10px 0;">
                진짜 기회에는 바로 반응해야 하지만, 상대의 페이크(가짜 신호)에 휘둘리면 손가락이 먼저 나가버립니다.
                층수가 올라갈수록 동시 계산까지 겹치며 <strong>주의 전환</strong>과 <strong>전두엽 브레이크</strong>가 시험대에 오릅니다.
            </p>
            <p style="margin: 0; color: #F8FAFC; font-weight: 600;">
                과부하로 멘탈 타워가 무너지기 전까지, 내 뇌는 몇 층을 버틸 수 있을까요?
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.info(
        "**진행 규칙**\n"
        "- **⚔️ 진짜 신호:** `[스킬 사용]` 클릭\n"
        f"- **⚠️ 가짜 신호({FAKE_START_FLOOR}층~):** `[참기]` 클릭\n"
        f"- **🧠 동시 계산({QUIZ_START_FLOOR}층~):** 퀴즈 답을 고른 뒤 행동 버튼 클릭"
    )

    if st.button("무대 올라가기 (게임 시작)", type="primary", use_container_width=True):
        reset_game(start_playing=True)
        st.rerun()

# --- 2. 플레이 ---
elif st.session_state.phase == "play":
    st.markdown(f"### 🔥 현재 **{st.session_state.floor}층** 도전 중")

    shown_blocks = min(st.session_state.floor, 10)
    tower_visual = "🧱" * shown_blocks
    overflow_text = (
        f" (+{st.session_state.floor - 10}층 고층 돌파 중)"
        if st.session_state.floor > 10
        else ""
    )
    msg_html = (
        f"<div style='margin-top:8px; color:#94A3B8; font-size:0.9rem;'>{st.session_state.last_msg}</div>"
        if st.session_state.last_msg
        else ""
    )

    st.markdown(
        f"""
        <div class="tower-box">
            <div style="font-size:0.85rem; color:#94A3B8; margin-bottom:6px;">
                멘탈 타워 상태{overflow_text}
            </div>
            <div style="font-size:1.35rem; letter-spacing:2px;">{tower_visual}</div>
            {msg_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

    ch = st.session_state.challenge
    if ch["type"] == "REAL":
        st.markdown(
            """
            <div class="signal-real">
                <div style="font-size:0.85rem; color:#34D399; font-weight:700;">TARGET SIGNAL</div>
                <h2 style="margin:4px 0;">⚔️ 진짜 교전 신호!</h2>
                <div style="color:#D1FAE5;">지금 [스킬 사용]을 누르세요</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="signal-fake">
                <div style="font-size:0.85rem; color:#F87171; font-weight:700;">FAKE / BAIT SIGNAL</div>
                <h2 style="margin:4px 0;">⚠️ 가짜 신호(페이크)!</h2>
                <div style="color:#FEE2E2;">속지 말고 [참기]를 누르세요</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if ch["quiz"] is not None:
        st.markdown(
            f"""
            <div class="quiz-card">
                <div style="font-size:0.8rem; color:#FBBF24; font-weight:700;">MULTITASKING MISSION</div>
                <div style="font-size:1.15rem; font-weight:700; margin-top:2px;">
                    🧠 동시 계산: {ch["quiz"]["question"]}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.radio(
            "계산 정답을 선택하세요",
            options=ch["quiz"]["choices"],
            key=f"quiz_radio_{st.session_state.round_id}",
            horizontal=True,
        )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("⚔️ 스킬 사용", type="primary", use_container_width=True):
            submit_action("CLICK")
            st.rerun()
    with col2:
        if st.button("🛡️ 참기 (PASS)", use_container_width=True):
            submit_action("PASS")
            st.rerun()

# --- 3. 게임 오버(타워 붕괴) ---
elif st.session_state.phase == "gameover":
    st.markdown(
        """
        <div class="signal-fake">
            <div style="font-size:0.85rem; color:#FCA5A5; font-weight:700;">OVERLOAD · TILT</div>
            <h1 style="margin:4px 0;">💥 멘탈 타워 붕괴!</h1>
            <div style="color:#FECACA;">전두엽 브레이크가 한계에 도달했습니다</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cleared_floors = max(0, st.session_state.floor - 1)
    rt_list = st.session_state.reaction_times
    avg_rt = round(sum(rt_list) / len(rt_list)) if rt_list else 0

    m1, m2, m3 = st.columns(3)
    m1.metric("돌파한 층수", f"{cleared_floors} 층")
    m2.metric("평균 반응 속도", f"{avg_rt} ms")
    m3.metric("가짜 신호 실수", f"{st.session_state.fake_hits} 회")

    st.divider()

    if st.session_state.fake_hits >= 2:
        st.error("### 🏷️ 판정: 광클 본능형")
        st.write(
            "자극이 들어올 때 손이 먼저 반응하는 경향이 뚜렷해 "
            "**교감신경 각성과 전두엽 억제 통제**의 균형이 빠르게 흔들렸습니다."
        )
    elif cleared_floors >= 6:
        st.success("### 🏷️ 판정: 롤파크 클러치 마스터")
        st.write(
            "가짜 신호와 동시 계산이 겹치는 구간에서도 "
            "**주의 전환과 충동 억제**를 안정적으로 버텨냈습니다!"
        )
    else:
        st.warning("### 🏷️ 판정: 과부하 주의보형")
        st.write(
            "여러 신호와 계산이 한꺼번에 들어올 때 "
            "**정보 처리 병목과 주의 전환 비용**이 빠르게 나타났습니다."
        )

    st.info(
        "**💡 생명과학·심리학 핵심 정리:** "
        "우리 뇌는 여러 과제를 완벽히 동시에 처리하기보다 **주의력을 빠르게 번갈아 전환**합니다. "
        "층수가 올라갈수록 실수가 늘고 타워가 무너지는 현상은 주의 전환 비용 증가, "
        "교감신경 각성 상승, 전두엽 조절 한계가 맞물린 결과입니다."
    )

    c_retry, c_home = st.columns(2)
    with c_retry:
        if st.button("다시 도전하기", type="primary", use_container_width=True):
            reset_game(start_playing=True)
            st.rerun()
    with c_home:
        if st.button("처음 화면으로", use_container_width=True):
            reset_game(start_playing=False)
            st.rerun()
