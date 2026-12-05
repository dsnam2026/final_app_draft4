-- HELLO WORLD — Supabase 표 만들기
-- Supabase → SQL Editor → New query → 이 파일 내용을 모두 붙여 넣고 → Run
-- 여러 번 실행해도 괜찮아요 (없는 것만 만들어요).

create extension if not exists pgcrypto;  -- gen_random_uuid()

-- 계정 (선생님 / 학생). 비밀번호는 salt + PBKDF2 해시로만 저장해요.
create table if not exists app_users (
  id            uuid primary key default gen_random_uuid(),
  username      text not null unique,
  display_name  text not null,
  role          text not null check (role in ('teacher', 'student')),
  salt          text not null,
  pw_hash       text not null,
  created_at    timestamptz not null default now(),
  last_seen     timestamptz
);

-- 학급. 학생은 join_code(6자리)로 들어와요.
create table if not exists classes (
  id          uuid primary key default gen_random_uuid(),
  teacher_id  uuid not null references app_users(id) on delete cascade,
  name        text not null,
  stage       text not null default 'elementary',   -- elementary | middle | high
  note        text default '',
  join_code   text not null unique,
  show_rank   boolean not null default true,
  created_at  timestamptz not null default now()
);

-- 학급 명단과 번호 (번호는 학급 안에서 겹치지 않아요)
create table if not exists enrollments (
  class_id    uuid not null references classes(id) on delete cascade,
  student_id  uuid not null references app_users(id) on delete cascade,
  serial_no   integer not null,
  joined_at   timestamptz not null default now(),
  primary key (class_id, student_id),
  unique (class_id, serial_no)
);

-- 단어 표시: star(저장) / known(외운) / missed(틀린, n = 틀린 횟수)
create table if not exists marks (
  user_id  uuid not null references app_users(id) on delete cascade,
  word     text not null,
  kind     text not null check (kind in ('star', 'known', 'missed')),
  n        integer not null default 1,
  primary key (user_id, word, kind)
);

-- 학습 이력 (XP · 리포트)
--   단어: first / hint / reveal / wrong / known · 출석: attend · 퍼펙트: perfect
--   지문: r_read(장면 읽음) · r_ok / r_ng(퀴즈)  · 문법: g_learn(학습) · g_ok / g_ng(퀴즈)
--   완료 보너스: r_clear / g_clear  (word = 문항 id) · 연속 출석 보너스: streak · 게임 한 판: game
create table if not exists events (
  id       bigint generated always as identity primary key,
  user_id  uuid not null references app_users(id) on delete cascade,
  ts       double precision not null,   -- 유닉스 시간(초)
  day      text not null,               -- 한국 날짜 YYYY-MM-DD
  word     text not null default '',
  kind     text not null,
  xp       integer not null default 0
);

-- 출석 (하루에 한 번)
create table if not exists attendance (
  user_id  uuid not null references app_users(id) on delete cascade,
  day      text not null,
  primary key (user_id, day)
);

-- 편지함 (응원 편지)
create table if not exists mails (
  id       bigint generated always as identity primary key,
  user_id  uuid not null references app_users(id) on delete cascade,
  day      text not null,
  sender   text not null,
  subject  text not null,
  body     text not null,
  unread   boolean not null default true
);

-- 학급 단어장 (예: Lesson 3). items = [{"w": "volunteer", "k": "자원봉사자", "ex": "..."}]
create table if not exists word_lists (
  id          uuid primary key default gen_random_uuid(),
  class_id    uuid not null references classes(id) on delete cascade,
  title       text not null,
  items       jsonb not null default '[]'::jsonb,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

-- 게임 랭킹 (가입한 사람만): game = quick(10초 단어 고르기) | match(단어 짝 맞추기) | crash(단어 크래시)
--   level = elementary | middle | high | all · score(점수 또는 맞힌 개수) · correct · total · ms(걸린 시간) · reach(크래시 도달 레벨)
create table if not exists game_scores (
  id          bigint generated always as identity primary key,
  user_id     uuid not null references app_users(id) on delete cascade,
  game        text not null check (game in ('quick', 'match', 'crash')),
  level       text not null default 'all',
  score       integer not null default 0,
  correct     integer not null default 0,
  total       integer not null default 0,
  ms          integer not null default 0,
  reach       integer not null default 0,
  created_at  timestamptz not null default now()
);

create index if not exists classes_teacher_idx     on classes (teacher_id);
create index if not exists enrollments_student_idx on enrollments (student_id);
create index if not exists events_user_day_idx     on events (user_id, day);
create index if not exists mails_user_idx          on mails (user_id);
create index if not exists word_lists_class_idx    on word_lists (class_id);
create index if not exists game_scores_game_idx    on game_scores (game, level);

-- 보안: RLS를 켜고 정책은 만들지 않아요 → 공개 anon 키로는 아무것도 읽을 수 없어요.
-- 앱은 Streamlit 서버에 있는 service_role(secret) 키로만 접속해요.
alter table app_users    enable row level security;
alter table classes      enable row level security;
alter table enrollments  enable row level security;
alter table marks        enable row level security;
alter table events       enable row level security;
alter table attendance   enable row level security;
alter table mails        enable row level security;
alter table word_lists   enable row level security;
alter table game_scores  enable row level security;
