"""💻 About this App — 'Hello Around the World' 여행 여권 콘셉트 소개 페이지 (영어 기본 · 한국어 해석 토글)

디자인
  · 첫 화면: 터미널 부팅 화면 (cat ABOUT.md · 한 줄씩 타이핑 · 깜빡이는 커서 · 통통 뛰는 지구)
  · 수업 정보 = 여권 신원 페이지, 학습 목표 = 여권에 찍힌 입국 도장
  · 나머지(만든 이유 · 수준 · 기능 · 시작하기)는 조용한 목록으로
  · 글꼴: JetBrains Mono(첫 화면) · Bricolage Grotesque(제목) · IBM Plex Sans KR(본문) · Silkscreen(도장, 픽셀 캐릭터와 짝) · IBM Plex Mono(여권 아래 기계 판독 줄)

app.py 메뉴 맨 위에 page("about.py", "About this App", "💻")로 연결되어 있어요.
단어 수 · 문법 · 배지 수 · 게임 목록은 앱의 실제 데이터에서 자동으로 가져와요.
"""
import html

import streamlit as st

from core import badges, games, ui
from core.config import STAGES
from core.lesson import VOCAB
from core.stage import LEVEL_ICON, PARTS, path

ui.guard()

TEAM = ""  # 예: "F26 Group 3 · 김OO, 이OO, 박OO" — 적으면 페이지 맨 아래에 보여요

E = html.escape
N_WORDS = {k: len(v) for k, v in VOCAB.items()}
N_BADGES = len(badges.FAMILIES) + len(badges.SPECIALS)
N_GAMES = len(games.GAMES)
NAME_EN = {"elementary": "Elementary", "middle": "Middle school", "high": "High school"}
GRAMMAR_EN = {"elementary": "3rd-person singular, questions with what and how",
              "middle": "present perfect, passive voice", "high": "relative pronouns, participle clauses"}
PART_EN = {"words": "Word study", "wquiz": "Word quiz", "read": "Reading", "rquiz": "Reading quiz",
           "gram": "Grammar study", "gquiz": "Grammar quiz"}
GAME_EN = {"quick": "10-Second Word Pick", "match": "Word Match", "crash": "Word Crash"}

ko_on = st.toggle("한국어 해석 보기", key="about_ko", help="영어 문장마다 아래에 한국어 해석을 보여 줘요.")


def T(en, ko, tag="span"):
    """영어 + 한국어 해석(토글을 켰을 때만 보이는 줄)"""
    return f"{E(en)}<{tag} class='hw-ko'>{E(ko)}</{tag}>"


CSS = """
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;800&family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;12..96,800&family=IBM+Plex+Sans+KR:wght@400;500;700&family=IBM+Plex+Mono:wght@500&family=Silkscreen&display=swap');
.hw{--ocean:#1c78c0;--deep:#123a5e;--leaf:#3f9e4d;--cheek:#e2566a;--sky:#f3f9fe;--ink:#17222d;--soft:#5b6f82;--rule:#cfe0ee;
 font-family:'IBM Plex Sans KR',system-ui,sans-serif;color:var(--ink);font-size:16px;line-height:1.65;margin-top:-.4rem}
.hw *{box-sizing:border-box}
.hw p{margin:0}
.hw .hw-ko{display:none;font-size:.86em;color:var(--soft);line-height:1.6;margin-top:.2rem}
.hw.ko .hw-ko{display:block}
.hw h2{font:800 1.65rem/1.15 'Bricolage Grotesque',sans-serif;letter-spacing:-.01em;margin:0 0 .35rem;color:var(--deep)}
.hw h2 .hw-ko{font:500 .95rem 'IBM Plex Sans KR',sans-serif;letter-spacing:0;margin-top:.3rem}
.hw section{margin:3.2rem 0 0}
.hw .hw-lede{color:var(--soft);max-width:36em;margin-bottom:1.3rem}

/* ── 첫 화면: 터미널 부팅 (cat ABOUT.md) */
.hw .hw-term{background:#1d2630;border-radius:12px;overflow:hidden;border:1px solid #0b1a2e;margin:.2rem 0 0}
.hw .hw-term .bar{height:30px;display:flex;align-items:center;gap:7px;padding:0 14px;background:#141b23}
.hw .hw-term .bar i{width:12px;height:12px;border-radius:50%;display:inline-block}
.hw .hw-term .bar span{margin-left:8px;font:500 .8rem 'JetBrains Mono',monospace;color:#9fb3c8}
.hw .hw-term .in{display:flex;gap:1.4rem;align-items:center;padding:1.2rem 1.4rem 1.4rem}
.hw .hw-term .sp{width:112px;height:112px;flex:none;background:url(@@M@@) center/contain no-repeat;image-rendering:pixelated;
 animation:hw-hop 2.6s ease-in-out infinite}
@keyframes hw-hop{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
.hw .hw-term .ln{font:500 .86rem/1.85 'JetBrains Mono',monospace;color:#9fb3c8;white-space:nowrap;overflow:hidden;width:0;
 animation:hw-type .7s steps(40) forwards}
.hw .hw-term .ln b{color:#5cc96a}.hw .hw-term .ln em{color:#f5c04a;font-style:normal;font-weight:700}
.hw .hw-term .ln:nth-child(1){animation-delay:.1s}.hw .hw-term .ln:nth-child(2){animation-delay:.8s}.hw .hw-term .ln:nth-child(3){animation-delay:1.5s}
@keyframes hw-type{to{width:100%}}
.hw .hw-term h1{margin:.45rem 0 .25rem;padding:0;font:800 clamp(2rem,6vw,2.7rem)/1.1 'JetBrains Mono',monospace;color:#5cc96a;letter-spacing:.01em}
.hw .hw-term h1::after{content:"_";margin-left:.35em;animation:hw-blink 1s steps(1) infinite}
@keyframes hw-blink{50%{opacity:0}}
.hw .hw-term p{color:#e3eef7;font-size:1.02rem;line-height:1.65;max-width:40em}
.hw .hw-term .hw-ko{color:#8fb3d1}
@media (max-width:640px){.hw .hw-term .in{flex-direction:column;text-align:center}.hw .hw-term .ln{margin:0 auto;font-size:.78rem}}
@media (prefers-reduced-motion:reduce){.hw .hw-term *{animation:none !important}.hw .hw-term .ln{width:auto}}

/* ── 여권 신원 페이지 */
.hw .hw-pass{position:relative;border-radius:14px;background:
 repeating-radial-gradient(circle at 85% 20%,rgba(28,120,192,.07) 0 1px,transparent 1px 9px),
 linear-gradient(160deg,#fbfdff,#eaf4fb);border:1px solid #b9d3e8;padding:1.3rem 1.4rem 0;overflow:hidden}
.hw .hw-pass-top{display:flex;justify-content:space-between;align-items:baseline;gap:1rem;font-size:.8rem;color:var(--soft);
 border-bottom:1px solid var(--rule);padding-bottom:.5rem;margin-bottom:1rem}
.hw .hw-pass-top b{font:800 1.05rem 'Bricolage Grotesque',sans-serif;color:var(--deep);letter-spacing:.02em}
.hw .hw-pass-body{display:grid;grid-template-columns:120px 1fr;gap:1.3rem}
.hw .hw-photo{width:120px;height:148px;border-radius:6px;background:#fff url(@@M@@) center 40%/78% no-repeat;image-rendering:pixelated;
 border:1px solid var(--rule);box-shadow:inset 0 0 0 5px #fff,inset 0 0 0 6px var(--rule)}
.hw dl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.75rem 1.4rem;margin:0}
.hw dl div.w{grid-column:1/-1}
.hw dt{font-size:.74rem;color:var(--soft)}
.hw dd{margin:0;font-weight:500;line-height:1.45}
.hw dd .lv{display:block}
.hw dd .lv small{color:var(--soft);font-weight:400}
.hw .hw-mrz{margin:1.2rem -1.4rem 0;padding:.6rem 1.4rem .7rem;background:#fff;border-top:1px dashed #b9d3e8;
 font:500 .8rem/1.55 'IBM Plex Mono',monospace;color:var(--deep);letter-spacing:.12em;white-space:nowrap;overflow:hidden;text-overflow:clip}

/* ── 입국 도장 (학습 목표) */
.hw .hw-stamps{display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:1.1rem 1rem;margin-top:1.4rem}
.hw .hw-stamp{--c:var(--ocean);border:2.5px solid var(--c);border-radius:10px;padding:.75rem .9rem .85rem;position:relative;
 transform:rotate(var(--r,0deg));background:rgba(255,255,255,.7)}
.hw .hw-stamp::before{content:"";position:absolute;inset:3px;border:1px solid var(--c);border-radius:7px;opacity:.55;pointer-events:none}
.hw .hw-stamp b{display:block;font:400 .8rem 'Silkscreen',monospace;color:var(--c);letter-spacing:.02em;margin-bottom:.35rem}
.hw .hw-stamp p{font-size:.9rem;line-height:1.55}

/* ── 만든 이유: 조용한 두 단 목록 */
.hw .hw-why{border-top:1px solid var(--rule)}
.hw .hw-why div{display:grid;grid-template-columns:minmax(150px,13rem) 1fr;gap:.4rem 1.4rem;padding:.95rem 0;border-bottom:1px solid var(--rule)}
.hw .hw-why h3{margin:0;font:600 1.08rem/1.3 'Bricolage Grotesque',sans-serif;color:var(--deep)}
.hw .hw-why h3 .hw-ko{font:500 .82rem 'IBM Plex Sans KR',sans-serif}
.hw .hw-why p{font-size:.95rem;color:#2c3a47}

/* ── 수준 세 갈래 */
.hw .hw-routes{display:grid;grid-template-columns:repeat(3,1fr);gap:0;border:1px solid var(--rule);border-radius:12px;overflow:hidden;background:#fff}
.hw .hw-route{padding:1rem 1.05rem 1.1rem;border-left:1px solid var(--rule)}
.hw .hw-route:first-child{border-left:0}
.hw .hw-route .em{font-size:1.5rem;line-height:1}
.hw .hw-route h3{margin:.35rem 0 .15rem;font:800 1.15rem 'Bricolage Grotesque',sans-serif;color:var(--deep)}
.hw .hw-route .n{font:800 2.2rem/1 'Bricolage Grotesque',sans-serif;color:var(--ocean)}
.hw .hw-route .n small{font:500 .82rem 'IBM Plex Sans KR',sans-serif;color:var(--soft);margin-left:.25rem}
.hw .hw-route p{font-size:.86rem;color:var(--soft);margin-top:.45rem}
.hw .hw-parts{display:flex;flex-wrap:wrap;gap:.4rem;margin-top:.9rem}
.hw .hw-parts span{font-size:.85rem;border:1px solid var(--rule);background:#fff;border-radius:999px;padding:.15rem .75rem}

/* ── 기능 목록 */
.hw .hw-feats{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1.1rem 2rem;margin-top:1.2rem}
.hw .hw-feat{display:grid;grid-template-columns:2rem 1fr;gap:.1rem .6rem}
.hw .hw-feat .ic{font-size:1.35rem;line-height:1.5rem;grid-row:span 2}
.hw .hw-feat h3{margin:0;font:600 1rem/1.5rem 'Bricolage Grotesque',sans-serif;color:var(--deep)}
.hw .hw-feat p{font-size:.9rem;color:#3a4a59;line-height:1.55}

/* ── 시작하기 (진짜 순서라서 번호를 써요) */
.hw .hw-start{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1.6rem;margin-top:1.2rem}
.hw .hw-start h3{margin:0 0 .6rem;font:800 1.15rem 'Bricolage Grotesque',sans-serif;color:var(--deep)}
.hw .hw-start ol{margin:0;padding:0;list-style:none;counter-reset:s}
.hw .hw-start li{counter-increment:s;display:grid;grid-template-columns:1.9rem 1fr;gap:.6rem;padding:.55rem 0;border-top:1px solid var(--rule);font-size:.93rem}
.hw .hw-start li::before{content:counter(s);width:1.6rem;height:1.6rem;border-radius:50%;background:var(--deep);color:#fff;
 font:800 .85rem/1.6rem 'Bricolage Grotesque',sans-serif;text-align:center;margin-top:.1rem}
.hw .hw-start .menu{font-weight:700;color:var(--ocean)}

.hw footer{margin:3rem 0 .5rem;padding-top:1rem;border-top:2px solid var(--deep);display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;
 font-size:.85rem;color:var(--soft)}
.hw footer b{color:var(--deep)}

@media (max-width:640px){
 .hw .hw-pass-body{grid-template-columns:1fr}.hw .hw-photo{width:96px;height:118px}
 .hw dl,.hw .hw-feats,.hw .hw-start{grid-template-columns:1fr}
 .hw .hw-why div{grid-template-columns:1fr}
 .hw .hw-routes{grid-template-columns:1fr}.hw .hw-route{border-left:0;border-top:1px solid var(--rule)}.hw .hw-route:first-child{border-top:0}
}
""".replace("@@M@@", ui.MASCOT_URI)

# ── 1. 첫 화면: 터미널 부팅 화면 (한 줄씩 타이핑 · 깜빡이는 커서 · 통통 뛰는 지구)
hero = f"""<div class='hw-term'><div class='bar'><i style='background:#e8515c'></i><i style='background:#f5c04a'></i>
<i style='background:#5cc96a'></i><span>~/hello-world $ cat ABOUT.md</span></div><div class='in'>
<div class='sp' role='img' aria-label='HELLO WORLD mascot'></div><div>
<div class='ln'><b>✓</b> loading lesson 3 · <em>"Hello Around the World"</em></div>
<div class='ln'><b>✓</b> {len(STAGES)} levels · {sum(N_WORDS.values())} words · {len(PARTS)} study pages per level</div>
<div class='ln'><b>✓</b> {N_GAMES} ranked games · {N_BADGES} badges · ready.</div>
<h1>HELLO WORLD</h1>
<p>{T("A web app for learning how people say hello around the world — in English. One story comes in three levels "
      "(elementary, middle and high school): study the words, the reading and the grammar, then challenge your classmates "
      "in word games. Teachers create classes and follow each student’s learning.",
      "세계 여러 나라의 인사를 영어로 배우는 웹 앱이에요. 같은 이야기를 초등 · 중학교 · 고등학교 수준으로 나눠, 단어 · 지문 · 문법을 "
      "공부하고 게임으로 실력을 겨뤄요. 선생님은 학급을 만들어 학생 한 명 한 명의 학습을 살펴볼 수 있어요.")}</p>
</div></div></div>"""

# ── 2. 여권 신원 페이지 (수업 정보)
levels = "".join(f"<span class='lv'>{LEVEL_ICON[k]} {NAME_EN[k]} · {N_WORDS[k]} words "
                 f"<small>({E(GRAMMAR_EN[k])})</small><span class='hw-ko'>{E(v['name'])} · 단어 {N_WORDS[k]}개 · {E(v['grammar'])}</span></span>"
                 for k, v in STAGES.items())
mrz1 = "P<KORHELLO<<WORLD<<LESSON<3<<HELLO<AROUND<THE<WORLD<<<<<<<<<<<<<<<<<<<<"
mrz2 = f"HW2026L03<<{sum(N_WORDS.values()):02d}WORDS<<{len(STAGES)}LEVELS<<{N_GAMES}GAMES<<{N_BADGES}BADGES<<<<<<<<<<<<<<<"
passport = f"""<section><h2>{T("Who it’s for", "누구를 위한 앱인가요")}</h2>
<div class='hw-pass'><div class='hw-pass-top'><b>HELLO WORLD</b><span>{T("Learning passport · Lesson 3", "학습 여권 · 3과")}</span></div>
<div class='hw-pass-body'><div class='hw-photo' role='img' aria-label='mascot photo'></div><dl>
<div class='w'><dt>{T("Lesson", "단원")}</dt><dd>Lesson 3 · Hello Around the World</dd></div>
<div><dt>{T("Holder", "대상")}</dt><dd>{T("Korean learners of English, elementary to high school", "초등학생부터 고등학생까지, 영어를 배우는 한국 학생")}</dd></div>
<div><dt>{T("Valid for", "사용 장면")}</dt><dd>{T("Class time, one device each, and review at home", "수업 중 1인 1기기, 그리고 집에서 복습")}</dd></div>
<div class='w'><dt>{T("Levels", "수준")}</dt><dd>{levels}</dd></div>
<div class='w'><dt>{T("Topic", "주제")}</dt><dd>{T("Greetings differ from country to country, but the respect behind them is the same.",
                                                "나라마다 인사 방법은 다르지만, 그 속에 담긴 존중은 같아요.")}</dd></div>
</dl></div><div class='hw-mrz'>{E(mrz1)}<br>{E(mrz2)}</div></div></section>"""

# ── 3. 입국 도장 (학습 목표)
goals = [
    ("GREETINGS", "var(--cheek)", "-2deg", True,
     "Describe the handshake, la bise, the hongi, the wai and the bow in English.",
     "악수, 라 비즈, 홍이, 와이, 절을 영어로 설명할 수 있어요."),
    ("KEY WORDS", "var(--ocean)", "1.5deg", False,
     "Know the key words (" + ", ".join(f"{NAME_EN[k].split()[0].lower()} {n}" for k, n in N_WORDS.items())
     + ") and how the story uses them.",
     "수준별 핵심 단어(" + ", ".join(f"{STAGES[k]['name']} {n}" for k, n in N_WORDS.items()) + "개)의 뜻과 지문 속 쓰임을 알아요."),
    ("EVIDENCE", "var(--leaf)", "-1deg", False,
     "Read scene by scene and point to the sentence that proves an answer.",
     "장면별로 읽고, 답의 근거가 되는 문장을 찾아요."),
    ("GRAMMAR", "var(--deep)", "2deg", True,
     "Spot the level’s grammar in real sentences from the story, then use it.",
     "지문 속 실제 문장에서 수준별 문법을 찾아내고 직접 써요."),
    ("RESPECT", "var(--cheek)", "-1.5deg", False,
     "Explain why different greetings can share the same meaning: welcome and respect.",
     "서로 다른 인사가 환영과 존중이라는 같은 뜻을 담고 있음을 설명해요."),
]
stamps = f"""<section><h2>{T("What you’ll be able to do", "이 앱으로 할 수 있게 되는 것")}</h2>
<p class='hw-lede'>{T("Each goal is a stamp in the passport.", "학습 목표 하나하나가 여권에 찍히는 도장이에요.")}</p>
<div class='hw-stamps'>""" + "".join(
    f"<div class='hw-stamp{' round' if rnd else ''}' style='--c:{c};--r:{r}'><b>{E(t)}</b><p>{T(en, ko)}</p></div>"
    for t, c, r, rnd, en, ko in goals) + "</div></section>"

# ── 4. 만든 이유
whys = [
    ("Words come from the story", "단어는 지문에서", "Every word card uses a sentence from the reading, so new words are met in context, not in a list.",
     "단어 카드의 예문은 모두 지문에서 가져왔어요. 단어를 목록이 아니라 맥락 속에서 만나요."),
    ("One story, three levels", "한 이야기, 세 수준",
     "Elementary, middle and high school versions share one topic, so a mixed class can work on the same story at different levels.",
     "초등 · 중학교 · 고등학교가 같은 주제를 나눠요. 수준이 섞인 학급도 같은 이야기를 각자 수준에 맞게 공부해요."),
    ("A hint before the answer", "정답보다 힌트 먼저",
     "A first mistake shows one example sentence from the story and a second try. A second mistake shows the answer with an explanation.",
     "처음 틀리면 지문 속 예문 한 문장과 다시 풀 기회를 줘요. 두 번 틀리면 정답과 해설을 보여 줘요."),
    ("Teachers can see everything", "선생님이 한눈에",
     "Classes, class numbers, search, bulk accounts, and reports for the whole class and for each student, with the hardest items on top.",
     "학급, 번호, 검색, 계정 일괄 생성, 그리고 학급 전체와 학생 개인의 리포트. 가장 어려워한 문제가 맨 위에 보여요."),
    ("Reasons to come back", "다시 오고 싶게",
     f"XP and levels, attendance streaks, {N_BADGES} badges and {N_GAMES} ranked word games.",
     f"XP와 레벨, 연속 출석, 배지 {N_BADGES}개, 랭킹 단어 게임 {N_GAMES}종."),
]
why = f"<section><h2>{T('Why it works this way', '이렇게 만든 이유')}</h2><div class='hw-why'>" + "".join(
    f"<div><h3>{T(h, hk, 'span')}</h3><p>{T(p, pk)}</p></div>" for h, hk, p, pk in whys) + "</div></section>"

# ── 5. 수준 세 갈래
routes = "".join(
    f"<div class='hw-route'><div class='em'>{LEVEL_ICON[k]}</div><h3>{T(NAME_EN[k], v['name'])}</h3>"
    f"<div class='n'>{N_WORDS[k]}<small>words</small></div><p>{T(GRAMMAR_EN[k].capitalize(), v['grammar'])}</p></div>"
    for k, v in STAGES.items())
parts = "".join(f"<span>{T(PART_EN[p], n)}</span>" for p, n in PARTS)
level_html = (f"<section><h2>{T('Three levels, six pages each', '세 수준, 수준마다 여섯 쪽')}</h2>"
              f"<p class='hw-lede'>{T('Start with any page. There is no fixed order.', '어느 쪽에서 시작해도 돼요. 정해진 순서는 없어요.')}</p>"
              f"<div class='hw-routes'>{routes}</div><div class='hw-parts'>{parts}</div></section>")

# ── 6. 기능
feats = [
    ("💡", "Hints, not answers", "힌트 먼저", "A miss shows one English example sentence. No translation.", "틀리면 영어 예문 한 문장만 보여 줘요. 해석은 없어요."),
    ("🔊", "Listen", "듣기", "Every word and sentence can be read aloud at your speed.", "모든 단어와 문장을 원하는 속도로 들을 수 있어요."),
    ("⚡", "XP and levels", "XP와 레벨", "Studying earns XP. First-try answers earn more.", "공부하면 XP가 쌓여요. 한 번에 맞히면 더 많이 받아요."),
    ("📅", "Attendance", "출석", "Daily stamps, a weekly goal and streak bonuses.", "매일 출석 도장, 주간 목표, 연속 출석 보너스가 있어요."),
    ("🏅", f"{N_BADGES} badges", f"배지 {N_BADGES}개", "Bronze, silver and gold tiers, plus special badges.", "브론즈 · 실버 · 골드 등급과 특별 배지가 있어요."),
    ("🎮", f"{N_GAMES} ranked games", f"랭킹 게임 {N_GAMES}종", ", ".join(GAME_EN.values()) + ".",
     "10초 단어 고르기, 단어 짝 맞추기, 단어 크래시."),
    ("⭐", "My words", "내 단어", "Saved, missed and known words in one place.", "저장한 단어, 틀린 단어, 외운 단어를 한곳에서 봐요."),
    ("📈", "Reports", "리포트", "Accuracy, weak words and missed questions for students and teachers.",
     "학생과 선생님이 정답률, 약한 단어, 틀린 문제를 확인해요."),
]
feat_html = (f"<section><h2>{T('What’s inside', '들어 있는 기능')}</h2><div class='hw-feats'>" + "".join(
    f"<div class='hw-feat'><span class='ic'>{ic}</span><h3>{T(t, tk, 'span')}</h3><p>{T(p, pk)}</p></div>"
    for ic, t, tk, p, pk in feats) + "</div></section>")


# ── 7. 시작하기 (메뉴 이름은 앱 화면 그대로 한국어로)
def steps(items):
    return "<ol>" + "".join(f"<li><span>{T(en, ko)}</span></li>" for en, ko in items) + "</ol>"


M = lambda s: f"<span class='hw-menu'>{E(s)}</span>"  # noqa: E731
student = [("Sign up with an ID and your name. Add your teacher’s class code now or later in Settings.",
            "아이디와 이름으로 가입해요. 학급 코드는 지금 넣거나 나중에 설정에서 넣어요."),
           ("Choose your level in the left menu and open any page.", "왼쪽 메뉴에서 수준을 고르고 아무 쪽이나 열어요."),
           ("Play the games and check the leaderboard.", "게임을 하고 랭킹을 확인해요."),
           ("Look back at your attendance, badges and report.", "출석, 배지, 리포트로 내 기록을 돌아봐요.")]
teacher = [("Sign up and choose Teacher as your role.", "가입할 때 역할을 선생님으로 골라요."),
           ("Create a class and share its class code with students.", "학급을 만들고 학급 코드를 학생들에게 알려 줘요."),
           ("Manage students by class number, search, bulk accounts or password reset.",
            "번호로 학생을 관리하고, 검색하고, 계정을 한꺼번에 만들거나 비밀번호를 초기화해요."),
           ("Open the class report and each student’s report.", "학급 리포트와 학생 개인 리포트를 열어 봐요.")]
start_html = (f"<section><h2>{T('Getting started', '시작하기')}</h2>"
              f"<p class='hw-lede'>{T('Menu names in the app are in Korean: ', '앱의 메뉴 이름은 한국어예요: ')}"
              f"{M('새로 가입')} (sign up), {M('설정')} (settings), {M('내 학급')} (my classes), "
              f"{M('학생 관리')} (students), {M('학급 리포트')} (class report).</p>"
              f"<div class='hw-start'><div><h3>{T('Students', '학생')}</h3>{steps(student)}</div>"
              f"<div><h3>{T('Teachers', '선생님')}</h3>{steps(teacher)}</div></div></section>")

foot = (f"<footer><span>{T('Built with Python, Streamlit and Supabase. Games in HTML and JavaScript.', 'Python, Streamlit, Supabase로 만들었어요. 게임은 HTML과 JavaScript예요.')}</span>"
        + (f"<b>{E(TEAM)}</b>" if TEAM else "") + "</footer>")

page = (f"<style>{CSS}</style><div class='hw{' ko' if ko_on else ''}'>{hero}{passport}{stamps}{why}"
        f"{level_html}{feat_html}{start_html}{foot}</div>")
if hasattr(st, "html"):
    st.html(page)
else:  # 아주 오래된 Streamlit
    st.markdown(page, unsafe_allow_html=True)

st.markdown("")
cols = st.columns(len(STAGES))
for col, k in zip(cols, STAGES):
    with col:
        st.page_link(path(k, "read"), label=f"{NAME_EN[k]} reading", icon=LEVEL_ICON[k])
