
import streamlit as st
import random
import time
from streamlit_autorefresh import st_autorefresh

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="PRO PLAYER LAB",
    page_icon="🎮",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #10131c;
    color: #ffffff;
}
h1, h2, h3 {
    color: #ffffff;
}
div.stButton > button {
    width: 100%;
    border-radius: 8px;
    min-height: 45px;
    background-color: #252d40;
    color: white;
    border: 1px solid #47536b;
}
div.stButton > button:hover {
    background-color: #e63946;
    color: white;
    border-color: #e63946;
}
[data-testid="stMetric"] {
    background-color: #1b2231;
    padding: 15px;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# 세션 데이터 초기화
defaults = {
    "aim_active": False,
    "aim_hits": 0,
    "aim_misses": 0,
    "aim_times": [],
    "aim_target": 0,
    "aim_target_time": 0,
    "aim_start": 0,

    "mt_active": False,
    "mt_round": 0,
    "mt_answers": {},
    "mt_correct": 0,
    "mt_total": 0,
    "mt_data": {},
    "mt_start": 0,

    "sj_active": False,
    "sj_index": 0,
    "sj_correct": 0,
    "sj_total": 0,
    "sj_start": 0,

    "results": {}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# 2. 공통 함수
# ==========================================

def make_mt_round():
    return {
        "resource": random.randint(10, 100),
        "radar": random.choice(["RED", "BLUE", "GREEN"]),
        "shield": random.randint(10, 100)
    }


def get_grade(score):
    if score >= 90:
        return "PRO"
    elif score >= 75:
        return "SEMI-PRO"
    elif score >= 60:
        return "AMATEUR"
    else:
        return "ROOKIE"


def remaining(start, duration):
    return max(0, duration - (time.time() - start))


# 테스트가 진행 중일 때 자동 새로고침
if any([
    st.session_state.aim_active,
    st.session_state.mt_active,
    st.session_state.sj_active
]):
    st_autorefresh(interval=250, key="game_refresh")


# ==========================================
# 3. 메인 화면
# ==========================================

st.title("🎮 PRO PLAYER LAB")
st.caption("PLAYER TRAINING SYSTEM | TEST YOUR LIMITS")

st.markdown("""
**프로게이머를 꿈꾸는 당신의 역량을 확인하세요.**

세 가지 테스트를 통해 게임 수행 능력을 측정하고
자신의 강점과 보완할 부분을 발견할 수 있습니다.
""")

menu = st.sidebar.radio(
    "TRAINING MENU",
    [
        "🏠 HOME",
        "🎯 AIM TEST",
        "🧠 MULTITASKING",
        "⚡ SITUATION JUDGMENT",
        "📊 PLAYER REPORT"
    ]
)


# ==========================================
# 4. AIM TEST
# ==========================================

if menu == "🎯 AIM TEST":

    st.header("🎯 AIM TRAINING")
    st.write("나타나는 표적을 빠르게 클릭하세요.")
    st.info("제한 시간 30초 | 표적은 무작위 위치에 등장합니다.")

    if not st.session_state.aim_active:

        if st.button("START AIM TEST"):
            st.session_state.aim_active = True
            st.session_state.aim_hits = 0
            st.session_state.aim_misses = 0
            st.session_state.aim_times = []
            st.session_state.aim_start = time.time()
            st.session_state.aim_target_time = time.time()
            st.session_state.aim_target = random.randint(0, 24)
            st.rerun()

    else:

        elapsed = time.time() - st.session_state.aim_start
        left = max(0, 30 - elapsed)

        if left <= 0:
            st.session_state.aim_active = False

            times = st.session_state.aim_times
            accuracy = (
                st.session_state.aim_hits /
                max(1, st.session_state.aim_hits +
                    st.session_state.aim_misses) * 100
            )

            avg = sum(times) / len(times) if times else 0

            st.session_state.results["aim"] = {
                "hits": st.session_state.aim_hits,
                "accuracy": accuracy,
                "average": avg
            }

            st.rerun()

        c1, c2, c3 = st.columns(3)
        c1.metric("TIME LEFT", f"{left:.1f}s")
        c2.metric("HITS", st.session_state.aim_hits)
        c3.metric("MISSES", st.session_state.aim_misses)

        st.progress(left / 30)

        st.subheader("TARGET ZONE")

        for r in range(5):
            cols = st.columns(5)

            for c in range(5):
                idx = r * 5 + c

                if idx == st.session_state.aim_target:
                    label = "🎯 TARGET"
                else:
                    label = "·"

                if cols[c].button(
                    label,
                    key=f"aim_{idx}_{st.session_state.aim_hits}_{st.session_state.aim_misses}",
                    disabled=left <= 0
                ):

                    if idx == st.session_state.aim_target:

                        reaction = (
                            time.time() -
                            st.session_state.aim_target_time
                        ) * 1000

                        st.session_state.aim_times.append(reaction)
                        st.session_state.aim_hits += 1

                        st.session_state.aim_target = random.randint(0, 24)
                        st.session_state.aim_target_time = time.time()

                    else:
                        st.session_state.aim_misses += 1

                    st.rerun()

    if "aim" in st.session_state.results and not st.session_state.aim_active:
        result = st.session_state.results["aim"]

        st.success("AIM TEST COMPLETE!")

        a, b, c = st.columns(3)
        a.metric("HITS", result["hits"])
        b.metric("ACCURACY", f'{result["accuracy"]:.1f}%')
        c.metric("AVG REACTION", f'{result["average"]:.0f} ms')

        st.caption("표적이 나타난 시점부터 정확히 클릭할 때까지의 시간입니다.")


# ==========================================
# 5. MULTITASKING TEST
# ==========================================

elif menu == "🧠 MULTITASKING":

    st.header("🧠 MULTITASKING TRAINING")

    st.write("""
    여러 정보를 동시에 확인하고 필요한 대응을 선택하세요.
    세 가지 상황이 한 번에 제시됩니다.
    """)

    st.info("""
    RESOURCE: 30 이하 → 보급 필요

    RADAR: RED → 위험 신호 확인 필요

    SHIELD: 20 이하 → 방어 필요
    """)

    if not st.session_state.mt_active:

        if st.button("START MULTITASKING TEST"):
            st.session_state.mt_active = True
            st.session_state.mt_round = 0
            st.session_state.mt_answers = {}
            st.session_state.mt_correct = 0
            st.session_state.mt_total = 0
            st.session_state.mt_data = make_mt_round()
            st.session_state.mt_start = time.time()
            st.rerun()

    else:

        elapsed = time.time() - st.session_state.mt_start
        left = max(0, 60 - elapsed)

        if left <= 0:
            st.session_state.mt_active = False

            score = (
                st.session_state.mt_correct /
                max(1, st.session_state.mt_total) * 100
            )

            st.session_state.results["mt"] = {
                "correct": st.session_state.mt_correct,
                "total": st.session_state.mt_total,
                "score": score
            }
            st.rerun()

        st.metric("TIME LEFT", f"{left:.1f}s")
        st.progress(left / 60)

        data = st.session_state.mt_data
        answers = st.session_state.mt_answers

        st.subheader(
            f"ROUND {st.session_state.mt_round + 1} / 10"
        )

        # 세 가지 정보를 동시에 표시
        c1, c2, c3 = st.columns(3)

        c1.metric("RESOURCE", data["resource"])
        c2.metric("RADAR", data["radar"])
        c3.metric("SHIELD", data["shield"])

        st.divider()

        tasks = [
            ("resource", "보급", data["resource"] <= 30),
            ("radar", "위험 확인", data["radar"] == "RED"),
            ("shield", "방어", data["shield"] <= 20)
        ]

        st.write("각 상황에 대응이 필요한지 선택하세요.")

        for key, title, required in tasks:

            st.markdown(f"### {title}")

            if key not in answers:

                left_col, right_col = st.columns(2)

                if left_col.button(
                    "대응 필요",
                    key=f"{key}_yes_{st.session_state.mt_round}"
                ):
                    st.session_state.mt_answers[key] = True
                    st.rerun()

                if right_col.button(
                    "대응 불필요",
                    key=f"{key}_no_{st.session_state.mt_round}"
                ):
                    st.session_state.mt_answers[key] = False
                    st.rerun()

            else:
                st.success("선택 완료")

        # 세 과제 모두 답변했을 때 다음 라운드
        if len(answers) == 3:

            correct = sum(
                answers[key] == required
                for key, _, required in tasks
            )

            st.session_state.mt_correct += correct
            st.session_state.mt_total += 3

            if st.button("NEXT ROUND"):

                if st.session_state.mt_round >= 9:
                    st.session_state.mt_active = False

                    score = (
                        st.session_state.mt_correct /
                        max(1, st.session_state.mt_total) * 100
                    )

                    st.session_state.results["mt"] = {
                        "correct": st.session_state.mt_correct,
                        "total": st.session_state.mt_total,
                        "score": score
                    }

                else:
                    st.session_state.mt_round += 1
                    st.session_state.mt_answers = {}
                    st.session_state.mt_data = make_mt_round()

                st.rerun()

    if "mt" in st.session_state.results and not st.session_state.mt_active:

        result = st.session_state.results["mt"]

        st.success("MULTITASKING TEST COMPLETE!")

        st.metric("ACCURACY", f'{result["score"]:.1f}%')
        st.metric(
            "CORRECT ANSWERS",
            f'{result["correct"]} / {result["total"]}'
        )


# ==========================================
# 6. SITUATION JUDGMENT TEST
# ==========================================

elif menu == "⚡ SITUATION JUDGMENT":

    st.header("⚡ SITUATION JUDGMENT")
    st.write("주어진 정보를 분석하고 가장 합리적인 선택을 하세요.")

    questions = [
        {
            "q": "팀 프로젝트에서 제한 시간이 얼마 남지 않았습니다. 아직 두 가지 과제가 남아 있다면?",
            "options": [
                "쉬운 과제부터 무작정 진행한다.",
                "중요도와 소요 시간을 비교해 우선순위를 정한다.",
                "두 과제를 동시에 시작한다.",
                "다른 사람의 결정을 기다린다."
            ],
            "answer": 1
        },
        {
            "q": "여러 알림이 동시에 발생했습니다. 가장 먼저 해야 할 일은?",
            "options": [
                "모든 알림을 무시한다.",
                "가장 눈에 띄는 알림부터 확인한다.",
                "긴급성과 중요도를 기준으로 확인한다.",
                "무작위로 하나를 선택한다."
            ],
            "answer": 2
        },
        {
            "q": "현재 정보가 부족하지만 결정을 내려야 합니다. 가장 적절한 행동은?",
            "options": [
                "확인 가능한 정보를 먼저 수집한다.",
                "무조건 빠르게 결정한다.",
                "다른 사람에게 전부 맡긴다.",
                "아무것도 하지 않는다."
            ],
            "answer": 0
        },
        {
            "q": "계획한 방법이 예상과 다르게 작동합니다. 어떻게 해야 할까요?",
            "options": [
                "기존 방법을 계속 고집한다.",
                "문제를 파악하고 대안을 검토한다.",
                "무조건 포기한다.",
                "문제의 원인을 무시한다."
            ],
            "answer": 1
        },
        {
            "q": "여러 선택지가 있지만 하나만 선택할 수 있습니다. 가장 좋은 판단 기준은?",
            "options": [
                "가장 익숙한 선택",
                "가장 먼저 떠오른 선택",
                "목표와 조건에 가장 적합한 선택",
                "가장 복잡해 보이는 선택"
            ],
            "answer": 2
        },
        {
            "q": "팀원 한 명이 중요한 정보를 놓쳤습니다. 가장 적절한 대응은?",
            "options": [
                "그대로 진행한다.",
                "상황을 공유하고 정보를 다시 확인한다.",
                "팀원을 비난한다.",
                "모든 계획을 취소한다."
            ],
            "answer": 1
        }
    ]

    if not st.session_state.sj_active:

        if st.button("START JUDGMENT TEST"):
            st.session_state.sj_active = True
            st.session_state.sj_index = 0
            st.session_state.sj_correct = 0
            st.session_state.sj_total = 0
            st.session_state.sj_start = time.time()
            st.rerun()

    else:

        elapsed = time.time() - st.session_state.sj_start
        left = max(0, 60 - elapsed)

        if left <= 0:
            st.session_state.sj_active = False

            score = (
                st.session_state.sj_correct /
                max(1, st.session_state.sj_total) * 100
            )

            st.session_state.results["sj"] = {
                "correct": st.session_state.sj_correct,
                "total": st.session_state.sj_total,
                "score": score
            }
            st.rerun()

        index = st.session_state.sj_index

        if index >= len(questions):
            st.session_state.sj_active = False

            score = (
                st.session_state.sj_correct /
                max(1, st.session_state.sj_total) * 100
            )

            st.session_state.results["sj"] = {
                "correct": st.session_state.sj_correct,
                "total": st.session_state.sj_total,
                "score": score
            }
            st.rerun()

        q = questions[index]

        st.metric("TIME LEFT", f"{left:.1f}s")
        st.progress(left / 60)

        st.subheader(f"QUESTION {index + 1} / 6")
        st.markdown(f"### {q['q']}")

        choice = st.radio(
            "가장 적절한 답을 선택하세요.",
            q["options"],
            key=f"sj_choice_{index}"
        )

        if st.button("SUBMIT ANSWER"):

            selected = q["options"].index(choice)

            if selected == q["answer"]:
                st.session_state.sj_correct += 1

            st.session_state.sj_total += 1
            st.session_state.sj_index += 1
            st.rerun()

    if "sj" in st.session_state.results and not st.session_state.sj_active:

        result = st.session_state.results["sj"]

        st.success("JUDGMENT TEST COMPLETE!")

        st.metric("ACCURACY", f'{result["score"]:.1f}%')
        st.metric(
            "CORRECT ANSWERS",
            f'{result["correct"]} / {result["total"]}'
        )


# ==========================================
# 7. PLAYER REPORT
# ==========================================

elif menu == "📊 PLAYER REPORT":

    st.header("📊 PLAYER PERFORMANCE REPORT")

    results = st.session_state.results

    if not results:

        st.info("테스트를 완료하면 결과가 여기에 표시됩니다.")

    else:

        scores = {}

        if "aim" in results:

            aim = results["aim"]

            aim_accuracy = aim["accuracy"]
            aim_speed = max(0, 100 - aim["average"] / 10)

            scores["AIM"] = round(
                aim_accuracy * 0.5 + aim_speed * 0.5
            )

        if "mt" in results:
            scores["MULTITASKING"] = round(
                results["mt"]["score"]
            )

        if "sj" in results:
            scores["JUDGMENT"] = round(
                results["sj"]["score"]
            )

        average = sum(scores.values()) / len(scores)
        grade = get_grade(average)

        st.markdown(f"## 🏆 {grade}")

        st.metric("TOTAL PERFORMANCE", f"{average:.1f} / 100")

        st.divider()

        for name, score in scores.items():
            st.write(f"**{name}**")
            st.progress(score)
            st.write(f"{score} / 100")

        st.divider()

        st.subheader("DETAILED RECORD")

        if "aim" in results:
            st.write("🎯 AIM")
            st.write(
                f"평균 반응속도: {results['aim']['average']:.0f}ms"
            )
            st.write(
                f"명중 횟수: {results['aim']['hits']}"
            )
            st.write(
                f"명중률: {results['aim']['accuracy']:.1f}%"
            )

        if "mt" in results:
            st.write("🧠 MULTITASKING")
            st.write(
                f"정답: {results['mt']['correct']} / "
                f"{results['mt']['total']}"
            )

        if "sj" in results:
            st.write("⚡ SITUATION JUDGMENT")
            st.write(
                f"정답: {results['sj']['correct']} / "
                f"{results['sj']['total']}"
            )

        st.caption(
            "본 결과는 앱 내 게임 수행 결과이며 "
            "실제 프로게이머 적성이나 인지능력을 진단하지 않습니다."
        )

        if st.button("RESET ALL RECORDS"):
            for key in defaults:
                st.session_state[key] = defaults[key]
            st.rerun()


# ==========================================
# 8. 하단
# ==========================================

st.divider()
st.caption("PRO PLAYER LAB | ESPORTS TRAINING SYSTEM")
