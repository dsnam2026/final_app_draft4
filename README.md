# 🎓 Final Project: HELLO WORLD

## 1. Project Information

| Item | Description |
|---|---|
| Group | Group [Number] |
| Members | [Names] |
| Selected textbook lesson | Lesson 3 |
| Lesson topic | [Topic] |
| Target learners | [School level and grade] |
| Lesson duration | [e.g., 45 minutes] |
| Learning Focus 1 | [Language learning area] |
| Learning Focus 2 | [Language learning area] |
| Streamlit website | [Website link] |
| Video tour | [Video link] |

## 2. Lesson Overview

[Briefly introduce the lesson topic, target learners, and the overall purpose of your lesson.]

### Learning Objectives

By the end of the lesson, students will be able to:

- [Learning objective related to Focus 1]
- [Learning objective related to Focus 2]

## 3. Lesson Plan

| Stage | Time | Teacher Activities | Learner Activities | Digital Resources |
|---|---:|---|---|---|
| Introduction | [ ] min | | | |
| Learning Activity 1 | [ ] min | | | |
| Learning Activity 2 | [ ] min | | | |
| Review and Assessment | [ ] min | | | |
| **Total** | **[ ] min** | | | |

## 4. Learning Activities

### 4.1. Learning Focus 1: [Language Learning Area]

- **Activity title:** [ ]
- **Teacher:** [ ]
- **Learners:** [ ]
- **Digital resources:** [page of the website and how it supports learning]
- **Assessment:** Learners — [ ] · Teacher — [ ]

### 4.2. Learning Focus 2: [Language Learning Area]

- **Activity title:** [ ]
- **Teacher:** [ ]
- **Learners:** [ ]
- **Digital resources:** [ ]
- **Assessment:** Learners — [ ] · Teacher — [ ]

## 5. Website Structure

A multipage Streamlit app (`st.navigation`) with a coding theme ("HELLO WORLD") and a pixel Earth mascot.
The sidebar menu always shows every section: **🌍 앱 소개** at the top, then **🌱 초등 · 🌿 중학교 · 🌳 고등학교**, each with its own six learning sub-pages. There is **no fixed order**: students can start anywhere. Every sub-page shows a progress board for that level and shortcuts to the other five pages.

| Page | Who | Main content and function |
|---|---|---|
| 🔑 로그인 | Everyone | 로그인 · 새로 가입 (student with optional class code / teacher) · 게스트 |
| 🌍 앱 소개 | Everyone | Introduction and how-to (to be added) |
| 🃏 단어 학습 | Students | Lesson 3 key words (초등 15 · 중학교 15 · 고등학교 20): flip flashcards with the sentence from the passage + Korean translation, listening, ☆ 저장 / □ 외웠어요, word list with filters |
| ✏️ 단어 퀴즈 | Students | 영→뜻 · 뜻→영 · 철자 쓰기; after a miss the hint is one example sentence from the passage (no translation); XP, perfect bonus |
| 📖 지문 읽기 | Students | Scene-by-scene reading, key words underlined (meaning on hover), optional grammar highlighting, listening, Korean translation on demand |
| 🔎 지문 퀴즈 | Students | One comprehension question per scene (with "read this scene again"), evidence-based feedback, matching countries to greetings, main idea |
| 📐 문법 학습 | Students | Find the target grammar in the passage · rule table · passage examples (초등 3인칭 단수 · 의문문 / 중학교 현재완료 · 수동태 / 고등학교 관계대명사 · 분사구문) |
| ✅ 문법 퀴즈 | Students | Choose · fill in · sentence order; after a miss the hint is an example sentence from the passage (no translation); answer and explanation after two misses |
| ⏱️ 10초 단어 고르기 | Players | Pick the word for a meaning + gapped passage sentence, 10 seconds per question. Ranked by number correct, then by total time (per level) |
| 🔗 단어 짝 맞추기 | Players | Match words and meanings; matched cards are replaced by new ones. 3 minutes, combo bonus, ranked by score (per level) |
| ☄️ 단어 크래시 | Players | Type falling word meteors before they hit the Earth. 3 lives; Lv.1 초등 → Lv.2 중학교 → Lv.3 고등학교 → Lv.4 all (fast) → Lv.5 all (very fast) |
| 🏆 게임 랭킹 | Players | Top 5 of each game; all players or "우리 학급" only. Guests can practise but are not ranked |
| ⭐ 내 단어 · 📅 출석 · 🏅 배지 · 📊 리포트 · 💌 편지함 | Students | Saved/missed/known words; attendance stamp, weekly goal, streak rewards (3·7·14·30 days), calendar with daily XP; 15 badges (bronze/silver/gold + specials) with progress to the next tier; report; cheer-up letters |
| 📒 학급 단어장 · 🥇 학급 순위 | Students in a class | Extra teacher-made word lists; weekly class XP ranking |
| 🏫 내 학급 · 👥 학생 관리 · 🗂️ 학급 단어장 관리 · 📈 학급 리포트 | Teachers | Classes and class codes; roster with class numbers, search, password reset, bulk accounts; extra word lists; class report and each student's individual report (with badges) |
| ⚙️ 설정 | Everyone | Font, examples, synonym panel, voice, join a class, password, reset records |

### Learning design
- **Words in context:** every word card shows the word's sentence from the passage.
- **Reading in small chunks:** one scene at a time, one question per scene. Translation is hidden until needed so students try first. Feedback points to the evidence sentence.
- **Grammar from the passage (noticing · rule · practice):** students see the target form inside passage sentences, a short rule table, then recognition (choose) and production (fill in, sentence order) items.
- **Retrieval and feedback:** a miss gives a hint (an English example sentence only) and another try; two misses show the answer and explanation. First-try results are saved for the student's and teacher's reports.
- **Motivation:** XP and levels, attendance streak rewards, tiered badges, and ranked word games among registered players.

## 6. Video Tour

- **Video title:** [Title]
- **Duration:** [3–5 minutes]
- **Language:** English
- **Video link:** [Insert link] — also paste it into `VIDEO_URL` in `core/config.py` so the button appears in the app.

## 7. Design Rationale

[Explain the educational reasons behind your lesson and website design.]

## 8. Group Reflection

[Reflect on your experience of designing a lesson and developing digital learning resources.]

## 9. Resources and AI Use

### Learning Materials and References

- [Textbook information]
- Lesson 3 passages (elementary / middle / high versions) and key word lists
- Korean translations, comprehension questions and grammar practice written for this project

### Digital Tools

- Streamlit · GitHub · Supabase

### Generative AI

- AI tools used: [Names of AI tools]
- Conversation share link(s): [Insert link(s)]
- Conversation log PDF(s): [Filename(s) or link(s)]

## 10. Final Project Checklist

- [ ] Selected a textbook lesson
- [ ] Identified two complementary learning focuses
- [ ] Defined clear learning objectives
- [ ] Developed a lesson plan
- [x] Built a multipage Streamlit app
- [ ] Integrated digital learning activities
- [ ] Tested page navigation and external links
- [ ] Tested all learning activities and functions
- [ ] Checked classroom usability
- [ ] Deployed the app to Streamlit Cloud
- [ ] Created a 3–5 minute video tour in English
- [ ] Added the video link to the website
- [ ] Prepared two representative activity demonstrations
- [ ] Prepared the group presentation
- [ ] Prepared AI conversation share links and PDFs for submission
- [ ] Submit Final project link and files online

---

## 🛠️ Setup and Deployment

### Files

```
app.py                    entry point (Main file path on Streamlit Cloud)
app_pages/                one file per page (18 level sub-pages: {elementary|middle|high}_{words|wquiz|read|rquiz|gram|gquiz}.py)
assets/mascot.png         pixel Earth mascot (also the browser tab icon)
components/hw_game/       HTML/JS of the three word games (a Streamlit component — upload this folder too)
core/lesson.py            ★ Lesson 3 content: words, passages + translations, questions, grammar (edit here)
core/                     shared code (Supabase, records, UI, words / reading / grammar engines, reports,
                          badges.py = badges, games.py = game rankings)
supabase_schema.sql       run once in Supabase
requirements.txt
.streamlit/config.toml
.streamlit/secrets.toml.example
```

### 1. Supabase
1. Create a project at supabase.com.
2. **SQL Editor → New query** → paste all of `supabase_schema.sql` → **Run**.
3. **Project Settings → API Keys**: copy the **Project URL** and the **service_role** key (or a `sb_secret_…` key).

> The key stays on the Streamlit server; students' browsers never see it. RLS is on with no policies, so the public anon key can't read the tables. **Never put the key in GitHub.**

### 2. GitHub
Upload all files and folders above, keeping the folder structure. Do not upload a real `secrets.toml`.

### 3. Streamlit Cloud
1. **Create app** → choose the repository → Main file path: `app.py`.
2. **Advanced settings → Secrets**: paste `.streamlit/secrets.toml.example` and fill in the URL and key.
3. Deploy. A teacher signs up (새로 가입 → 선생님), creates a class in **내 학급**, and shares the class code.

### Run locally (optional)
```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then edit it
streamlit run app.py
```
Without Supabase secrets the app still opens in guest mode.

---

*Designed by Group [Number]*

*Digital Literacy and English Education | Fall 2026*
