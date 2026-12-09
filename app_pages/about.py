"""💻 About this App — HELLO WORLD만의 '코딩' 콘셉트 소개 페이지 (영어 기본 · 한국어 해석 토글)

app.py 메뉴 맨 위에 page("about.py", "About this App", "💻")로 연결되어 있어요.
단어 수 · 문법 · 배지 수 · 게임 목록은 앱의 실제 데이터에서 자동으로 가져와요.
"""
import html

import streamlit as st

from core import badges, games, ui
from core.config import STAGES
from core.lesson import PASSAGES, VOCAB
from core.stage import LEVEL_ICON, PART_ICON, PARTS, path

ui.guard()

TEAM = ""  # 예: "3조 · 김OO, 이OO, 박OO" — 적으면 페이지 맨 아래에 보여요

E = html.escape
N_WORDS = {k: len(v) for k, v in VOCAB.items()}
N_BADGES = len(badges.FAMILIES) + len(badges.SPECIALS)

st.markdown("""<style>
.ab-term{background:var(--term);border-radius:10px;overflow:hidden;margin:.2rem 0 1.1rem;border:1px solid #0b1a2e}
.ab-term .bar{height:28px;display:flex;align-items:center;gap:6px;padding:0 12px;background:#141b23}
.ab-term .bar i{width:11px;height:11px;border-radius:50%;display:inline-block}
.ab-term .bar span{margin-left:8px;font:500 .74rem var(--mono);color:#9fb3c8 !important}
.ab-term .in{display:flex;gap:1.2rem;align-items:center;padding:1rem 1.3rem 1.2rem}
.ab-term .sp{width:96px;height:96px;flex:none;background:url(@@M@@) center/contain no-repeat;image-rendering:pixelated;
 animation:ab-hop 2.6s ease-in-out infinite}
@keyframes ab-hop{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}
.ab-term .ln{font:500 .8rem/1.75 var(--mono);color:#7d95aa !important;white-space:nowrap;overflow:hidden;width:0;
 animation:ab-type .7s steps(40) forwards}
.ab-term .ln b{color:#5cc96a !important}.ab-term .ln em{color:#f5c04a !important;font-style:normal}
.ab-term .ln:nth-child(1){animation-delay:.1s}.ab-term .ln:nth-child(2){animation-delay:.8s}.ab-term .ln:nth-child(3){animation-delay:1.5s}
@keyframes ab-type{to{width:100%}}
.ab-term h1{margin:.35rem 0 .1rem;padding:0;font:700 2.1rem var(--mono) !important;color:#fff !important;letter-spacing:.02em}
.ab-term h1 span{color:#5cc96a !important}
.ab-term h1::after{content:"_";color:#5cc96a;animation:ab-blink 1s steps(1) infinite}
@keyframes ab-blink{50%{opacity:0}}
.ab-term p{margin:0;color:#cfe4f6 !important;font-size:.95rem;line-height:1.6}
.ab-h{display:flex;align-items:baseline;gap:.6rem;margin:1.6rem 0 .55rem}
.ab-h b{font:700 1.2rem var(--mono)}.ab-h b::before{content:"## ";color:var(--grnD)}
.ab-h small{color:var(--sub);font-size:.85rem}
.ab-code{background:#fff;border:1px solid var(--line);border-left:4px solid var(--acc);border-radius:8px;padding:.8rem 1rem;
 font:500 .86rem/1.8 var(--mono);overflow-x:auto;white-space:pre-wrap}
.ab-code .k{color:var(--accD) !important;font-weight:700}.ab-code .s{color:var(--grnD) !important}
.ab-code .c{color:var(--mid) !important;font-style:italic}.ab-code .n{color:#c2410c !important;font-weight:700}
.ab-test{background:#fff;border:1px solid var(--line);border-radius:8px;overflow:hidden}
.ab-test div{display:grid;grid-template-columns:auto 1fr;gap:.2rem .7rem;padding:.55rem .9rem;border-top:1px solid var(--face)}
.ab-test div:first-child{border-top:0}
.ab-test i{font-style:normal;font:700 .72rem/1.6rem var(--mono);color:#fff !important;background:var(--grn);border-radius:4px;padding:0 .45rem;grid-row:span 2;align-self:start;margin-top:.1rem}
.ab-test code{font:700 .84rem var(--mono);color:var(--ink);background:none;padding:0}
.ab-test span{font-size:.9rem;color:var(--sub)}
.ab-sum{font:500 .78rem var(--mono);color:var(--grnD) !important;margin:.35rem 0 0 .2rem}
.ab-log{position:relative;padding-left:1.3rem}
.ab-log::before{content:"";position:absolute;left:.42rem;top:.5rem;bottom:.5rem;width:2px;background:var(--line)}
.ab-c{position:relative;background:#fff;border:1px solid var(--line);border-radius:8px;padding:.6rem .9rem .7rem;margin-bottom:.6rem}
.ab-c::before{content:"";position:absolute;left:-1.18rem;top:.85rem;width:12px;height:12px;border-radius:50%;background:#fff;border:3px solid var(--acc)}
.ab-c .hd{font:500 .74rem var(--mono);color:var(--mid) !important}.ab-c .hd b{color:#c2410c !important}
.ab-c .m{font-weight:700;margin:.15rem 0 .2rem}.ab-c .m code{font:700 .8rem var(--mono);color:var(--grnD);background:var(--grnL);border-radius:4px;padding:0 .35rem;margin-right:.35rem}
.ab-c p{margin:0;font-size:.88rem;color:var(--sub) !important;line-height:1.65}
.ab-tree{background:#fff;border:1px solid var(--line);border-radius:8px;padding:.8rem 1rem;font:500 .86rem/1.85 var(--mono);white-space:pre;overflow-x:auto}
.ab-tree .d{color:var(--accD) !important;font-weight:700}.ab-tree .c{color:var(--mid) !important}
.ab-mods{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px}
.ab-mod{background:#fff;border:1px solid var(--line);border-radius:8px;padding:.7rem .85rem;transition:transform .15s,box-shadow .15s}
.ab-mod:hover{transform:translateY(-2px);box-shadow:0 5px 14px rgba(28,120,192,.12)}
.ab-mod .im{font:500 .74rem var(--mono);color:var(--mid) !important}.ab-mod .im b{color:var(--accD) !important}
.ab-mod .t{font-weight:700;margin:.25rem 0 .15rem}
.ab-mod p{margin:0;font-size:.85rem;color:var(--sub) !important;line-height:1.6}
.ab-cmd{background:#fff;border:1px solid var(--line);border-radius:8px;overflow:hidden}
.ab-cmd div{padding:.55rem .9rem;border-top:1px solid var(--face)}.ab-cmd div:first-child{border-top:0}
.ab-cmd code{display:block;font:700 .82rem var(--mono);color:var(--ink);background:none;padding:0}
.ab-cmd code::before{content:"$ ";color:var(--grnD)}
.ab-cmd span{font-size:.88rem;color:var(--sub)}
.ab-stack{display:flex;flex-wrap:wrap;gap:6px;margin-top:.3rem}
.ab-ko{display:block;font-size:.8rem;color:var(--mid) !important;margin-top:.15rem;line-height:1.55}
.ab-term .ab-ko{color:#8fb3d1 !important;font-size:.85rem}
.ab-stack span{font:700 .76rem var(--mono);border:1px solid var(--line);background:#fff;border-radius:999px;padding:.15rem .7rem}
@media (max-width:640px){.ab-term .in{flex-direction:column;text-align:center}.ab-term .ln{margin:0 auto}}
@media (prefers-reduced-motion:reduce){.ab-term *{animation:none !important;width:auto !important}}
</style>""".replace("@@M@@", ui.MASCOT_URI), unsafe_allow_html=True)


KO = st.toggle("🇰🇷 한국어 해석 보기", key="about_ko", help="영어 문장마다 아래에 한국어 해석을 보여 줘요.")


def T(en, ko):
    """영어 문장 + (토글을 켜면) 한국어 해석"""
    return E(en) + (f"<span class='ab-ko'>{E(ko)}</span>" if KO else "")


def head(title, en, ko):
    st.markdown(f"<div class='ab-h'><b>{E(title)}</b><small>{E(en)}{' · ' + E(ko) if KO else ''}</small></div>",
                unsafe_allow_html=True)


NAME_EN = {"elementary": "Elementary", "middle": "Middle school", "high": "High school"}
GRAMMAR_EN = {"elementary": "3rd-person singular · questions (what, how)", "middle": "present perfect · passive voice",
              "high": "relative pronouns · participle clauses"}
PART_EN = {"words": "Word Study", "wquiz": "Word Quiz", "read": "Reading", "rquiz": "Reading Quiz",
           "gram": "Grammar Study", "gquiz": "Grammar Quiz"}
GAME_EN = {"quick": "10-Second Word Pick", "match": "Word Match", "crash": "Word Crash"}

# ── 1. 부팅 화면
st.markdown(f"""<div class='ab-term'><div class='bar'><i style='background:#e8515c'></i><i style='background:#f5c04a'></i>
<i style='background:#5cc96a'></i><span>~/hello-world $ cat ABOUT.md</span></div><div class='in'><div class='sp'></div><div>
<div class='ln'><b>✓</b> loading lesson 3 · <em>"{E(PASSAGES['middle']['title'])}"</em></div>
<div class='ln'><b>✓</b> {len(STAGES)} levels · {sum(N_WORDS.values())} words · {len(PARTS)} study pages per level</div>
<div class='ln'><b>✓</b> {len(games.GAMES)} ranked games · {N_BADGES} badges · ready.</div>
<h1>HELLO <span>WORLD</span></h1>
<p>{T("A web app for learning how people say hello around the world — in English. One story comes in three levels "
      "(elementary, middle and high school): study the words, the reading and the grammar, then challenge your classmates in "
      "word games. Teachers create classes and follow each student's learning.",
      "세계 여러 나라의 인사를 영어로 배우는 웹 앱이에요. 같은 이야기를 초등 · 중학교 · 고등학교 수준으로 나눠, 단어 · 지문 · 문법을 "
      "공부하고 게임으로 실력을 겨뤄요. 선생님은 학급을 만들어 학생 한 명 한 명의 학습을 살펴볼 수 있어요.")}</p>
</div></div></div>""", unsafe_allow_html=True)

# ── 2. 수업 정보 (설정 파일 모양)
head("lesson.config", "Who is it for?", "누구를 위한, 어떤 수업인가요?")


def cmt(en, ko):
    return f"<span class='c'># {E(en)}{' (' + E(ko) + ')' if KO else ''}</span>"


rows = "\n".join(
    f"  <span class='k'>{k}</span>:  {LEVEL_ICON[k]} <span class='s'>{NAME_EN[k]}</span>   "
    + cmt(f"{N_WORDS[k]} words · grammar: {GRAMMAR_EN[k]}", f"{v['name']} · 단어 {N_WORDS[k]}개 · 문법 {v['grammar']}")
    for k, v in STAGES.items())
st.markdown(f"""<div class='ab-code'><span class='k'>lesson</span>:   <span class='s'>"Lesson 3 · Hello Around the World"</span>
<span class='k'>topic</span>:    <span class='s'>"Different greetings, the same respect"</span>   {cmt("greetings in different countries", "나라마다 다른 인사와 그 속의 존중")}
<span class='k'>learners</span>: <span class='s'>"Korean EFL learners, elementary to high school"</span>   {cmt("pick the level that fits you", "초등~고등학생 · 수준에 맞는 페이지를 골라요")}
<span class='k'>levels</span>:
{rows}
<span class='k'>setting</span>:  <span class='s'>"In class (one device each) + review at home"</span>   {cmt("records are saved to your account", "수업 중 1인 1기기 · 집에서 복습 · 기록은 계정에 저장")}</div>""",
            unsafe_allow_html=True)

# ── 3. 학습 목표 (테스트 통과 모양)
head("learning_goals.py", "After using this app, you can…", "이 앱으로 공부하면 할 수 있게 돼요")
goals = [
    ("test_greetings_around_the_world()",
     "Describe greetings in English: the handshake (USA), la bise (France), the hongi (New Zealand), the wai (Thailand) and bowing (Korea).",
     "미국의 악수, 프랑스의 라 비즈, 뉴질랜드의 홍이, 태국의 와이, 한국의 절을 영어로 설명할 수 있어요."),
    ("test_key_words()",
     "Learn the meaning and use of the key words (" + " · ".join(f"{NAME_EN[k]} {n}" for k, n in N_WORDS.items())
     + ") through sentences from the story.",
     "수준별 핵심 단어(" + " · ".join(STAGES[k]["name"] + f" {n}" for k, n in N_WORDS.items())
     + "개)의 뜻과 쓰임을 지문 속 문장으로 익혀요."),
    ("test_read_with_evidence()", "Read the story scene by scene and find the sentence that supports each answer.",
     "지문을 장면별로 읽고, 답의 근거가 되는 문장을 찾아 이해를 확인해요."),
    ("test_grammar_in_context()", "Spot the target grammar in real sentences from the story, then use it yourself.",
     "지문에 실제로 쓰인 문장에서 수준별 목표 문법을 찾아내고 직접 써 봐요."),
    ("test_respect_differences()", "Understand that greetings differ, but the respect and welcome behind them are the same.",
     "인사 방법은 달라도 그 안에 담긴 존중과 환영의 마음은 같다는 것을 이해해요."),
]
st.markdown("<div class='ab-test'>" + "".join(
    f"<div><i>PASS</i><code>{E(c)}</code><span>{T(en, ko)}</span></div>" for c, en, ko in goals) + "</div>"
    f"<div class='ab-sum'>======== {len(goals)} passed ========</div>", unsafe_allow_html=True)

# ── 4. 왜 이렇게 만들었나요 (커밋 기록 모양)
head("git log --why", "Why we built it this way", "설계에 담은 생각")
commits = [
    ("a1c3e07", "Words live in the story", "단어는 지문 속 문장으로",
     "Every word card uses a sentence from the story students will read, so words are learned in context, not as a list.",
     "단어 카드의 예문은 모두 우리가 읽을 지문에서 가져왔어요. 단어를 따로 외우는 대신, 이야기 속에서 어떻게 쓰이는지 함께 보며 익혀요."),
    ("4be92d1", "One story, three levels", "한 이야기, 세 수준",
     "The same topic comes as elementary, middle and high school readings and grammar, so every student in one class can find the right level.",
     "같은 주제를 초등 · 중학교 · 고등학교 수준의 지문과 문법으로 나눴어요. 한 교실 안에서도 학생마다 알맞은 수준을 고를 수 있어요."),
    ("7f0d5aa", "No instant answers", "틀려도 바로 정답을 주지 않아요",
     "After one miss, students get an example sentence from the story as a hint and try again. After two misses, they see the answer and an explanation. First-try results go to the report.",
     "한 번 틀리면 지문 속 예문 한 문장을 힌트로 보여 주고 다시 풀게 해요. 두 번 틀리면 정답과 해설을 보여 줘요. 처음에 맞혔는지는 리포트에 따로 기록해요."),
    ("c52e19b", "Built for teachers, too", "선생님을 위한 학급 관리",
     "Teachers create classes, manage and search students by class number, and see both class and individual reports, including the hardest questions and words.",
     "선생님이 학급을 만들고 번호로 학생을 관리·검색하며, 학급 전체와 학생 개인의 리포트를 볼 수 있어요. 어려워하는 문제와 단어도 한눈에 보여요."),
    ("e8d4f26", "Reasons to come back", "계속하고 싶게 만드는 장치",
     f"XP and levels, attendance stamps with streak rewards, {N_BADGES} badges and {len(games.GAMES)} ranked word games keep students coming back.",
     f"XP와 레벨, 출석 도장과 연속 출석 보상, 배지 {N_BADGES}개, 친구들과 겨루는 단어 게임 {len(games.GAMES)}종으로 꾸준히 돌아오게 했어요."),
]
st.markdown("<div class='ab-log'>" + "".join(
    f"<div class='ab-c'><div class='hd'>commit <b>{h}</b></div><div class='m'><code>feat</code>{T(m, mk)}</div><p>{T(p, pk)}</p></div>"
    for h, m, mk, p, pk in commits) + "</div>", unsafe_allow_html=True)

# ── 5. 앱 구조 (폴더 트리 모양)
head("tree ~/hello-world", "Start anywhere — there is no fixed order", "어디서 시작해도 괜찮아요 · 정해진 순서는 없어요")
desc = {"words": ("story-sentence cards · listening · save", "지문 속 예문 카드 · 듣기 · 저장"),
        "wquiz": ("EN→KO · KO→EN · spelling", "영→뜻 · 뜻→영 · 철자 쓰기"),
        "read": ("scene by scene · key words · translation", "장면별 읽기 · 핵심 단어 · 해석 보기"),
        "rquiz": ("one question per scene · evidence", "장면별 이해 확인 · 근거 문장"),
        "gram": ("find it in the story · rule table", "지문에서 문법 찾기 · 규칙 표"),
        "gquiz": ("choose · fill in · word order", "고르기 · 빈칸 쓰기 · 문장 배열")}
lv = "  ".join(f"{LEVEL_ICON[k]} {NAME_EN[k]}" for k in STAGES)
lines = [f"<span class='d'>hello-world/</span>",
         f"├── <span class='d'>{lv}</span>   " + cmt(f"{len(PARTS)} pages in each level", f"수준마다 아래 {len(PARTS)}쪽")]
for i, (p, name) in enumerate(PARTS):
    br = "└──" if i == len(PARTS) - 1 else "├──"
    lines.append(f"│   {br} {PART_ICON[p]} {PART_EN[p]:<14} " + cmt(desc[p][0], f"{name} · {desc[p][1]}"))
lines += [f"├── <span class='d'>🎮 Games</span>      " + cmt(" · ".join(f"{g['icon']} {GAME_EN[k]}" for k, g in games.GAMES.items()), "게임"),
          "├── <span class='d'>📚 My study</span>   " + cmt("my words · attendance · badges · report · mailbox", "내 단어 · 출석 · 배지 · 리포트 · 편지함"),
          "└── <span class='d'>👩‍🏫 Teacher</span>    " + cmt("classes · students · class word lists · class report", "내 학급 · 학생 관리 · 학급 단어장 · 학급 리포트")]
st.markdown("<div class='ab-tree'>" + "\n".join(lines) + "</div>", unsafe_allow_html=True)
cols = st.columns(len(STAGES))
for col, k in zip(cols, STAGES):
    with col:
        st.page_link(path(k, "read"), label=f"{NAME_EN[k]} reading", icon=LEVEL_ICON[k])

# ── 6. 기능 (모듈 모양)
head("import features", "What's inside", "이런 기능이 들어 있어요")
mods = [
    ("hints", "💡", "Hint → retry → explanation", "힌트 → 다시 → 해설",
     "A miss gives one example sentence as a hint — no translation — so students think again on their own.",
     "틀리면 해석 없이 예문 한 문장만 힌트로 줘요. 스스로 다시 생각해 보게 해요."),
    ("speech", "🔊", "Listening", "듣기", "Hear every word and sentence read aloud, at the speed you choose.",
     "단어와 문장을 원어민 발음으로 듣고, 속도를 바꿀 수 있어요."),
    ("xp", "⚡", "XP · levels", "XP · 레벨", "Studying earns XP and levels you up. First-try answers earn more.",
     "공부할수록 XP가 쌓이고 레벨이 올라요. 처음에 맞힌 문제는 XP를 더 줘요."),
    ("attendance", "📅", "Attendance · streaks", "출석 · 연속 보상",
     "Studying stamps your attendance, and streaks earn bonus XP.", "공부하면 출석 도장이 찍히고, 연속 출석 일수에 따라 보너스 XP를 받아요."),
    ("badges", "🏅", f"{N_BADGES} badges", f"배지 {N_BADGES}개",
     "Bronze, silver and gold badges plus special ones, with progress toward the next tier.",
     "브론즈 · 실버 · 골드 등급 배지와 특별 배지가 있어요. 다음 등급까지 남은 양이 보여요."),
    ("games", "🎮", f"{len(games.GAMES)} ranked games", f"랭킹 게임 {len(games.GAMES)}종",
     " · ".join(GAME_EN.values()) + ": compete with registered players on the leaderboard.",
     "10초 단어 고르기 · 단어 짝 맞추기 · 단어 크래시로 가입한 친구들과 순위를 겨뤄요."),
    ("my_words", "⭐", "My words", "내 단어장", "Saved, missed and known words, all in one place for review.",
     "저장한 단어, 틀린 단어, 외운 단어를 모아 다시 볼 수 있어요."),
    ("classroom", "🏫", "Classes · class numbers", "학급 · 번호 관리",
     "Teachers share a class code, sort and search students by number, and reset passwords.",
     "선생님이 학급 코드를 나눠 주고, 학생을 번호로 정리·검색하고 비밀번호를 초기화해요."),
    ("reports", "📈", "Class · student reports", "학급 · 개인 리포트",
     "Accuracy, the hardest questions and words, and each student's record — at a glance.",
     "정답률, 어려워한 문제와 단어, 학생별 학습 기록을 선생님이 바로 확인해요."),
]
st.markdown("<div class='ab-mods'>" + "".join(
    f"<div class='ab-mod'><div class='im'>from hello_world import <b>{m}</b></div><div class='t'>{ic} {T(t, tk)}</div><p>{T(p, pk)}</p></div>"
    for m, ic, t, tk, p, pk in mods) + "</div>", unsafe_allow_html=True)

# ── 7. 시작하기 (명령어 모양)
head("./start.sh", "How to start", "처음이라면 이렇게 시작해요")


def cmds(items):
    st.markdown("<div class='ab-cmd'>" + "".join(f"<div><code>{E(c)}</code><span>{T(en, ko)}</span></div>"
                                                 for c, en, ko in items) + "</div>", unsafe_allow_html=True)


tab_s, tab_t = st.tabs(["🧑‍🎓 Students", "👩‍🏫 Teachers"])
with tab_s:
    cmds([
        ("signup --role student --class-code ABC123",
         "Create an ID and name in the '새로 가입' (Sign up) tab on the login page. Enter the class code from your teacher — or add it later in '설정' (Settings).",
         "로그인 화면의 '새로 가입'에서 아이디·이름을 만들어요. 학급 코드는 선생님께 받아 넣고, 없으면 나중에 설정에서 넣어도 돼요."),
        ("open --level elementary|middle|high",
         "Pick your level (초등 · 중학교 · 고등학교) in the left menu and start with any page you like: words, reading or grammar.",
         "왼쪽 메뉴에서 내 수준을 골라요. 단어 · 지문 · 문법 중 원하는 페이지부터 공부하면 돼요."),
        ("play --game", "Play word games and put your name on the 🏆 leaderboard.",
         "공부한 단어로 게임을 하고 🏆 랭킹에 이름을 올려 봐요."),
        ("check --report", "Check your attendance, badges and report, and retry the questions you missed.",
         "출석 · 배지 · 리포트에서 내 기록을 확인하고, 틀린 문제를 다시 풀어요."),
    ])
with tab_t:
    cmds([
        ("signup --role teacher", "In '새로 가입' (Sign up), choose '선생님' (Teacher) as your role.",
         "'새로 가입'에서 역할을 선생님으로 골라 계정을 만들어요."),
        ('create --class "Grade 1 Class 3" --level middle',
         "Create a class in '내 학급' (My classes) and give students the class code shown on screen.",
         "'내 학급'에서 학급을 만들고, 화면에 나오는 학급 코드를 학생들에게 알려 줘요."),
        ("manage --students",
         "In '학생 관리' (Students), sort class numbers, search by name, create accounts in bulk or reset passwords.",
         "'학생 관리'에서 번호를 정리하고, 이름으로 검색하고, 계정을 한꺼번에 만들거나 비밀번호를 초기화해요."),
        ("report --class --student",
         "In '학급 리포트' (Class report), see class accuracy, the hardest questions and each student's own report.",
         "'학급 리포트'에서 학급 전체의 정답률과 어려운 문제, 학생 한 명의 개인 리포트를 확인해요."),
    ])

# ── 8. 만든 도구
head("requirements.txt", "Built with", "이렇게 만들었어요")
st.markdown("<div class='ab-stack'><span>🐍 Python</span><span>Streamlit</span><span>Supabase</span>"
            "<span>HTML · CSS · JavaScript (games)</span><span>Web Speech (listening)</span></div>"
            + (f"<div class='ab-sum' style='margin-top:.8rem'>made by {E(TEAM)}</div>" if TEAM else ""),
            unsafe_allow_html=True)
