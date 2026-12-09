"""🗺️ Greetings Map — 보너스 활동: 세계 지도에서 나라를 누르면 그 나라의 인사말 · 뜻 · 인사 방법이 나와요.

  · 영어가 기본, '한국어 해석' 스위치를 켜면 문장마다 한국어 해석이 보여요.
  · 모든 문장에 듣기(TTS): 인사말은 그 나라 말 음성으로, 설명은 영어(또는 한국어)로 읽어 줘요.
    기기에 그 언어 음성이 없으면 로마자 발음을 영어 음성으로 읽어 줘요.
  · 대륙 버튼을 누르면 지도가 그 지역으로 확대돼요. 가 본 나라는 ✓ 표시되고 'Visited' 수가 올라가요.
  · Lesson 3 이야기에 나오는 나라(미국 · 프랑스 · 뉴질랜드 · 태국 · 한국)에는 ★ 표시가 있어요.

나라를 더하려면 아래 GREETINGS 목록에 한 줄을 추가하면 돼요 (iso = 두 글자 국가 코드, num = ISO 숫자 코드, lon/lat = 핀 위치).
지도 모양 데이터는 core/world_map_data.py에 있어요.
"""
import json

import streamlit as st
import streamlit.components.v1 as components

from core import ui
from core.world_map_data import COUNTRIES, H, W, project

ui.guard()

# region: asia · europe · africa · americas · oceania
GREETINGS = [
    dict(iso="kr", num="410", region="asia", lon=127.8, lat=36.4, story=True,
         en="South Korea", ko="대한민국", hello="안녕하세요", roman="Annyeonghaseyo", lang="ko-KR",
         mean_en="“Are you at peace?” — annyeong means peace and well-being.",
         mean_ko="“평안하신가요?”라는 뜻이에요. ‘안녕’은 평안하고 별일 없다는 말이에요.",
         how_en="People bow by bending at the waist. The bow is deeper and longer for elders and teachers. Friends often just nod or wave.",
         how_ko="허리를 굽혀 인사해요. 어른이나 선생님께는 더 깊이, 더 오래 숙여요. 친구끼리는 고개만 까딱하거나 손을 흔들기도 해요."),
    dict(iso="jp", num="392", region="asia", lon=138.5, lat=36.5,
         en="Japan", ko="일본", hello="こんにちは", roman="Konnichiwa", lang="ja-JP",
         mean_en="“Good day” — it comes from “today is…”, the start of an old greeting.",
         mean_ko="“좋은 하루예요”라는 뜻이에요. 옛날 인사말 ‘오늘은…’에서 나온 말이에요.",
         how_en="People bow (ojigi). A small bow is for friends; a deep bow shows more respect or a big thank-you. Handshakes are less common.",
         how_ko="허리를 숙여 인사해요(오지기). 친구에게는 가볍게, 존경이나 큰 감사를 나타낼 때는 깊게 숙여요. 악수는 흔하지 않아요."),
    dict(iso="cn", num="156", region="asia", lon=104.0, lat=34.0,
         en="China", ko="중국", hello="你好", roman="Nǐ hǎo", lang="zh-CN",
         mean_en="“You good” — a simple way to wish someone well.",
         mean_ko="“당신 좋아요”, 곧 잘 지내기를 바라는 간단한 인사예요.",
         how_en="A smile with a nod or a light handshake is common. People often greet the oldest person first.",
         how_ko="웃으며 고개를 끄덕이거나 가볍게 악수해요. 보통 가장 나이 많은 사람에게 먼저 인사해요."),
    dict(iso="mn", num="496", region="asia", lon=103.8, lat=46.8,
         en="Mongolia", ko="몽골", hello="Сайн байна уу?", roman="Sain baina uu?", lang="mn-MN",
         mean_en="“Are you well?”", mean_ko="“잘 지내세요?”라는 뜻이에요.",
         how_en="At the Lunar New Year (Tsagaan Sar), the younger person holds out both arms and gently supports the elder’s elbows from below. This greeting is called zolgokh.",
         how_ko="설날(차강 사르)에는 어린 사람이 두 팔을 내밀어 어른의 팔꿈치를 아래에서 살짝 받쳐 드려요. 이 인사를 ‘졸고흐’라고 해요."),
    dict(iso="th", num="764", region="asia", lon=101.0, lat=15.5, story=True,
         en="Thailand", ko="태국", hello="สวัสดี", roman="Sawasdee (khrap / kha)", lang="th-TH",
         mean_en="“Hello” and “goodbye”. Boys add khrap and girls add kha to be polite.",
         mean_ko="‘안녕하세요’와 ‘안녕히 가세요’ 둘 다예요. 공손하게 말할 때 남자는 ‘크랍’, 여자는 ‘카’를 붙여요.",
         how_en="People do the wai: press the palms together in front of the chest and bow the head a little. The higher the hands, the more respect.",
         how_ko="‘와이’를 해요. 두 손바닥을 가슴 앞에 모으고 고개를 살짝 숙여요. 손을 높이 올릴수록 더 큰 존경을 뜻해요."),
    dict(iso="vn", num="704", region="asia", lon=106.0, lat=16.0,
         en="Vietnam", ko="베트남", hello="Xin chào", roman="Sin chow", lang="vi-VN",
         mean_en="“Hello” — xin makes it polite.", mean_ko="‘안녕하세요’예요. ‘씬’이 말을 공손하게 해 줘요.",
         how_en="Younger people greet older people first, often with a slight bow of the head. In cities, a handshake is common too.",
         how_ko="어린 사람이 어른에게 먼저, 고개를 살짝 숙이며 인사해요. 도시에서는 악수도 많이 해요."),
    dict(iso="ph", num="608", region="asia", lon=121.8, lat=13.0,
         en="Philippines", ko="필리핀", hello="Kumusta po", roman="Koo-moos-tah po", lang="fil-PH",
         mean_en="“How are you?” — po is a word of respect.", mean_ko="“어떻게 지내세요?”라는 뜻이에요. ‘포’는 존댓말이에요.",
         how_en="Children greet elders with the mano: they take the elder’s right hand and gently press the back of it to their forehead, saying “Mano po.”",
         how_ko="아이들은 ‘마노’로 어른께 인사해요. 어른의 오른손을 잡아 손등을 자기 이마에 살짝 대며 “마노 포”라고 말해요."),
    dict(iso="id", num="360", region="asia", lon=113.0, lat=-2.0,
         en="Indonesia", ko="인도네시아", hello="Selamat pagi", roman="Suh-lah-mat pah-gee", lang="id-ID",
         mean_en="“Good morning” — selamat means safe and happy.", mean_ko="“좋은 아침이에요”라는 뜻이에요. ‘슬라맛’은 무사하고 행복하다는 말이에요.",
         how_en="People shake hands lightly, then often touch their right hand to their chest. It means “I greet you from my heart.”",
         how_ko="가볍게 악수한 뒤 오른손을 가슴에 대는 경우가 많아요. “진심으로 인사해요”라는 뜻이에요."),
    dict(iso="in", num="356", region="asia", lon=78.5, lat=22.0,
         en="India", ko="인도", hello="नमस्ते", roman="Namaste", lang="hi-IN",
         mean_en="“I bow to you.”", mean_ko="“당신께 고개 숙여 인사합니다”라는 뜻이에요.",
         how_en="Press your palms together near your chest and bow your head slightly while saying “Namaste.”",
         how_ko="두 손바닥을 가슴 가까이 모으고, “나마스테”라고 말하며 고개를 살짝 숙여요."),
    dict(iso="sa", num="682", region="asia", lon=45.0, lat=24.0,
         en="Saudi Arabia", ko="사우디아라비아", hello="السلام عليكم", roman="As-salamu alaykum", lang="ar-SA",
         mean_en="“Peace be upon you.” The reply is “Wa alaykum as-salam” — “and upon you, peace.”",
         mean_ko="“당신에게 평화가 있기를.” 대답은 “와 알라이쿰 앗살람(당신에게도 평화가)”이에요.",
         how_en="People shake hands with the right hand, and some then place it on the heart. Close friends of the same gender may kiss on the cheeks.",
         how_ko="오른손으로 악수하고, 그 손을 가슴에 얹기도 해요. 친한 동성 친구끼리는 볼에 입을 맞추기도 해요."),
    dict(iso="tr", num="792", region="asia", lon=35.0, lat=39.0,
         en="Turkey (Türkiye)", ko="튀르키예", hello="Merhaba", roman="Mehr-hah-bah", lang="tr-TR",
         mean_en="“Hello.”", mean_ko="‘안녕하세요’예요.",
         how_en="A handshake is common. On holidays, young people kiss an elder’s hand and then touch it to their forehead to show respect.",
         how_ko="보통 악수해요. 명절에는 젊은 사람이 어른의 손등에 입을 맞추고 그 손을 자기 이마에 대며 존경을 표해요."),
    dict(iso="ke", num="404", region="africa", lon=37.9, lat=0.3,
         en="Kenya", ko="케냐", hello="Jambo! Habari?", roman="Jahm-bo! Hah-bah-ree?", lang="sw-KE",
         mean_en="“Hello! What’s the news?” (Swahili)", mean_ko="“안녕! 요즘 어때?”라는 뜻이에요(스와힐리어).",
         how_en="People shake hands, sometimes for a long time, while asking about each other’s family and health. Rushing a greeting can seem rude.",
         how_ko="악수하면서 가족과 건강을 서로 물어요. 악수가 꽤 길어지기도 해요. 인사를 서두르면 무례해 보일 수 있어요."),
    dict(iso="et", num="231", region="africa", lon=39.5, lat=9.0,
         en="Ethiopia", ko="에티오피아", hello="ሰላም", roman="Selam", lang="am-ET",
         mean_en="“Peace.” (Amharic)", mean_ko="‘평화’라는 뜻이에요(암하라어).",
         how_en="Friends shake hands and gently bump their right shoulders together. Close friends may kiss three times on the cheeks.",
         how_ko="친구끼리는 악수하며 오른쪽 어깨를 가볍게 맞대요. 아주 친하면 볼에 세 번 입을 맞추기도 해요."),
    dict(iso="ng", num="566", region="africa", lon=8.0, lat=9.5,
         en="Nigeria", ko="나이지리아", hello="Ẹ káàárọ̀", roman="Eh kah-ah-roh (Yoruba: good morning)", lang="yo-NG",
         mean_en="“Good morning” to an elder, in Yoruba.", mean_ko="요루바어로 어른께 하는 “안녕히 주무셨어요”예요.",
         how_en="In Yoruba tradition, boys and men may lie down on the ground (dọ̀bálẹ̀) and girls and women kneel (kúnlẹ̀) to greet elders.",
         how_ko="요루바 전통에서는 어른께 인사할 때 남자는 바닥에 엎드리고(도발레), 여자는 무릎을 꿇어요(쿤레)."),
    dict(iso="za", num="710", region="africa", lon=25.0, lat=-29.0,
         en="South Africa", ko="남아프리카공화국", hello="Sawubona", roman="Sah-woo-boh-nah", lang="zu-ZA",
         mean_en="“I see you.” (Zulu) The reply is “Yebo, sawubona” — “Yes, I see you too.”",
         mean_ko="“나는 당신을 봅니다”(줄루어). 대답은 “예보, 사우보나(네, 나도 당신을 봐요)”예요.",
         how_en="A handshake is common, sometimes in three steps: a normal grip, a grip around the thumbs, then a normal grip again.",
         how_ko="보통 악수해요. 보통 손잡기 → 엄지끼리 감싸 잡기 → 다시 보통 손잡기, 세 단계로 하기도 해요."),
    dict(iso="gb", num="826", region="europe", lon=-1.8, lat=52.6,
         en="United Kingdom", ko="영국", hello="Hello! / Hiya!", roman="", lang="en-GB",
         mean_en="“Hello.” Hiya is a friendly, casual hello.", mean_ko="‘안녕하세요’예요. ‘하이야’는 친근한 인사예요.",
         how_en="People shake hands when they meet for the first time. Friends usually just smile and say “Hiya!” Close friends may hug.",
         how_ko="처음 만날 때 악수해요. 친구끼리는 웃으며 “하이야!”라고만 해요. 아주 친하면 포옹도 해요."),
    dict(iso="fr", num="250", region="europe", lon=2.5, lat=46.6, story=True,
         en="France", ko="프랑스", hello="Bonjour", roman="Bohn-zhoor", lang="fr-FR",
         mean_en="“Good day.”", mean_ko="“좋은 하루”라는 뜻이에요.",
         how_en="Friends and family do la bise: they touch cheeks and make a small kiss sound. Usually it is two, but it can be up to four depending on the region.",
         how_ko="친구와 가족은 ‘라 비즈’를 해요. 볼을 맞대며 쪽 소리를 내요. 보통 두 번이지만 지역에 따라 네 번까지 해요."),
    dict(iso="es", num="724", region="europe", lon=-3.7, lat=40.2,
         en="Spain", ko="스페인", hello="¡Hola!", roman="Oh-lah", lang="es-ES",
         mean_en="“Hello.”", mean_ko="‘안녕’이에요.",
         how_en="Friends greet with dos besos — two kisses, one on each cheek, usually starting with the right. Men often shake hands.",
         how_ko="친구끼리는 ‘도스 베소스’, 양쪽 볼에 한 번씩 입맞춤으로 인사해요. 보통 오른쪽 볼부터예요. 남자끼리는 악수를 많이 해요."),
    dict(iso="it", num="380", region="europe", lon=12.6, lat=42.8,
         en="Italy", ko="이탈리아", hello="Ciao!", roman="Chow", lang="it-IT",
         mean_en="“Hi” and also “bye” — used with friends.", mean_ko="친구에게 쓰는 ‘안녕’이에요. 만날 때와 헤어질 때 모두 써요.",
         how_en="Friends kiss on both cheeks. In formal situations people shake hands and say “Buongiorno.”",
         how_ko="친구끼리는 양쪽 볼에 입맞춤해요. 격식 있는 자리에서는 악수하며 “부온조르노”라고 해요."),
    dict(iso="de", num="276", region="europe", lon=10.4, lat=51.1,
         en="Germany", ko="독일", hello="Guten Tag!", roman="Goo-ten tahk", lang="de-DE",
         mean_en="“Good day.” Friends say “Hallo.”", mean_ko="“좋은 하루”라는 뜻이에요. 친구끼리는 “할로”라고 해요.",
         how_en="People give a firm handshake while looking the other person in the eye.",
         how_ko="상대의 눈을 바라보며 손을 힘 있게 잡고 악수해요."),
    dict(iso="ru", num="643", region="europe", lon=40.0, lat=56.5,
         en="Russia", ko="러시아", hello="Здравствуйте", roman="Zdrastvuyte", lang="ru-RU",
         mean_en="“Be healthy!” — the polite hello. Friends say “Privet!”",
         mean_ko="“건강하세요!”라는 뜻의 공손한 인사예요. 친구끼리는 “프리볫!”이라고 해요.",
         how_en="A firm handshake is common. Many people never shake hands across a doorway — it is thought to bring bad luck.",
         how_ko="힘 있게 악수해요. 문지방을 사이에 두고는 악수하지 않는 사람이 많아요. 불운을 부른다고 믿기 때문이에요."),
    dict(iso="gl", num="304", region="americas", lon=-41.0, lat=72.0,
         en="Greenland", ko="그린란드", hello="Aluu!", roman="Ah-loo", lang="kl-GL",
         mean_en="“Hi!” (Greenlandic)", mean_ko="‘안녕!’이에요(그린란드어).",
         how_en="In Inuit tradition, close family greet with a kunik: pressing the nose and upper lip against the other person’s cheek and breathing in gently.",
         how_ko="이누이트 전통에서 가까운 가족은 ‘쿠닉’으로 인사해요. 코와 윗입술을 상대 볼에 대고 살며시 숨을 들이마셔요."),
    dict(iso="us", num="840", region="americas", lon=-98.5, lat=39.5, story=True,
         en="United States", ko="미국", hello="Hello! / Hi!", roman="", lang="en-US",
         mean_en="“Hello.” Friends often say “Hey!” or “What’s up?”", mean_ko="‘안녕하세요’예요. 친구끼리는 “헤이!”나 “왓츠업?”이라고 해요.",
         how_en="People shake hands when they meet. Friends may wave, hug, high-five or fist-bump.",
         how_ko="처음 만나면 악수해요. 친구끼리는 손을 흔들거나, 포옹하거나, 하이파이브나 주먹 인사를 해요."),
    dict(iso="mx", num="484", region="americas", lon=-102.5, lat=23.6,
         en="Mexico", ko="멕시코", hello="¡Hola! ¿Qué tal?", roman="Oh-lah! Keh tahl?", lang="es-MX",
         mean_en="“Hi! How’s it going?”", mean_ko="“안녕! 어떻게 지내?”라는 뜻이에요.",
         how_en="People shake hands when they meet. Friends give an abrazo (a hug with pats on the back), and women often kiss one cheek.",
         how_ko="처음 만나면 악수해요. 친구끼리는 ‘아브라소’(등을 토닥이는 포옹)를 하고, 여성은 한쪽 볼에 입맞춤을 많이 해요."),
    dict(iso="br", num="076", region="americas", lon=-51.0, lat=-10.0,
         en="Brazil", ko="브라질", hello="Oi! / Olá!", roman="Oy / Oh-lah", lang="pt-BR",
         mean_en="“Hi!” (Portuguese)", mean_ko="‘안녕!’이에요(포르투갈어).",
         how_en="Brazilians are warm: friends hug and kiss on the cheek — one, two or three times depending on the city.",
         how_ko="브라질 사람들은 다정해요. 친구끼리 포옹하고 볼에 입맞춤하는데, 도시에 따라 한 번, 두 번, 세 번까지 해요."),
    dict(iso="ar", num="032", region="americas", lon=-64.0, lat=-34.0,
         en="Argentina", ko="아르헨티나", hello="¡Hola! ¿Cómo andás?", roman="Oh-lah! Koh-moh ahn-DAHS?", lang="es-AR",
         mean_en="“Hi! How are you doing?”", mean_ko="“안녕! 잘 지내?”라는 뜻이에요.",
         how_en="Friends and family greet with one kiss on the right cheek — even male friends do this.",
         how_ko="친구와 가족은 오른쪽 볼에 한 번 입맞춤으로 인사해요. 남자 친구끼리도 그렇게 해요."),
    dict(iso="nz", num="554", region="oceania", lon=172.5, lat=-41.5, story=True,
         en="New Zealand", ko="뉴질랜드", hello="Kia ora", roman="Kee-ah oh-rah", lang="mi-NZ",
         mean_en="“Be well” (Māori). It is used for hello and thank you.", mean_ko="“건강하세요”(마오리어). ‘안녕’과 ‘고마워’ 모두에 써요.",
         how_en="In the Māori hongi, two people press their noses and foreheads together and share the breath of life (hā).",
         how_ko="마오리의 ‘홍이’는 두 사람이 코와 이마를 맞대고 생명의 숨(하)을 나누는 인사예요."),
    dict(iso="au", num="036", region="oceania", lon=134.0, lat=-25.0,
         en="Australia", ko="호주", hello="G’day, mate!", roman="", lang="en-AU",
         mean_en="“Good day, friend!” — a casual hello.", mean_ko="“좋은 하루야, 친구!”라는 편한 인사예요.",
         how_en="Greetings are friendly and relaxed: a handshake, a wave, or just a smile and “G’day!”",
         how_ko="인사가 친근하고 편해요. 악수하거나 손을 흔들거나, 그냥 웃으며 “그다이!”라고 해요."),
    dict(iso="fj", num="242", region="oceania", lon=178.0, lat=-17.8,
         en="Fiji", ko="피지", hello="Bula!", roman="Boo-lah", lang="fj-FJ",
         mean_en="“Life!” — a wish for good health and happiness.", mean_ko="‘생명’이라는 뜻으로, 건강과 행복을 비는 인사예요.",
         how_en="People say “Bula!” with a big smile, often with a handshake and raised eyebrows. Visitors hear it everywhere.",
         how_ko="활짝 웃으며 “불라!”라고 해요. 악수하거나 눈썹을 살짝 올리기도 해요. 어디서나 들을 수 있는 인사예요."),
]

REGIONS = {  # 대륙 확대 범위: (서경, 남위, 동경, 북위)
    "world": None, "asia": (25, -12, 150, 58), "europe": (-25, 34, 62, 72), "africa": (-20, -37, 55, 38),
    "americas": (-170, -56, -25, 80), "oceania": (108, -48, 182, 2),
}


def region_box(b):
    if not b:
        return [0, 0, W, H]
    xs, ys = [], []
    for lon in (b[0], (b[0] + b[2]) / 2, b[2]):
        for lat in (b[1], (b[1] + b[3]) / 2, b[3]):
            x, y = project(lon, lat)
            xs.append(x)
            ys.append(y)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w, h = x1 - x0, y1 - y0
    if w / h > W / H:  # 지도 비율에 맞추기
        h2 = w * H / W
        y0, h = y0 - (h2 - h) / 2, h2
    else:
        w2 = h * W / H
        x0, w = x0 - (w2 - w) / 2, w2
    return [round(x0, 1), round(y0, 1), round(w, 1), round(h, 1)]


items = []
for g in GREETINGS:
    x, y = project(g["lon"], g["lat"])
    items.append({k: v for k, v in g.items() if k not in ("lon", "lat")} | {"x": x, "y": y, "story": g.get("story", False)})
data = dict(W=W, H=H, countries=[[c[0], c[1], c[2]] for c in COUNTRIES], items=items,
            regions={k: region_box(v) for k, v in REGIONS.items()})

ui.hero("BONUS ACTIVITY", "🗺️ Greetings Map",
        "Tap a flag to see how people say hello around the world. · 국기를 누르면 그 나라의 인사말과 인사 방법이 나와요.", "cheer")

HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700;800&family=Noto+Sans+KR:wght@400;500;700&family=Noto+Sans+Ethiopic:wght@500;700&display=swap" rel="stylesheet">
<style>
:root{--ink:#1d2630;--sub:#566a7d;--line:#c6daeb;--acc:#1c78c0;--accD:#135a92;--accL:#e1f0fd;--grn:#3a9f45;--grnD:#2b7d34;
 --sea:#cfe5f4;--land:#e3ecdf;--landB:#c9d8c3;--hit:#9fd39a;--hitH:#7cc276;--sel:#1c78c0;--star:#f5b82e;--term:#1d2630;
 --mono:'JetBrains Mono',Consolas,monospace;--f:'Noto Sans KR','Noto Sans Ethiopic',system-ui,sans-serif}
*{box-sizing:border-box}html,body{margin:0;background:transparent;font-family:var(--f);color:var(--ink)}
button{font-family:inherit}
.top{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px}
.chips{display:flex;gap:6px;flex-wrap:wrap;flex:1 1 360px}
.chip{border:1px solid var(--line);background:#fff;border-radius:999px;padding:5px 13px;font-size:13.5px;font-weight:700;cursor:pointer;color:var(--ink)}
.chip:hover{border-color:var(--acc)}.chip[aria-pressed=true]{background:var(--accL);border-color:var(--acc);color:var(--accD)}
.sw{display:flex;align-items:center;gap:7px;font-size:13.5px;font-weight:700;cursor:pointer;user-select:none}
.sw input{appearance:none;width:38px;height:22px;border-radius:999px;background:#c9d6e2;position:relative;cursor:pointer;transition:background .2s;margin:0}
.sw input::after{content:"";position:absolute;top:3px;left:3px;width:16px;height:16px;border-radius:50%;background:#fff;transition:left .2s}
.sw input:checked{background:var(--acc)}.sw input:checked::after{left:19px}
.visit{font:700 12.5px var(--mono);color:var(--grnD);white-space:nowrap}
.frame{position:relative;border:6px solid #e6eef5;border-radius:18px;background:var(--sea);overflow:hidden}
svg{display:block;width:100%;height:auto;touch-action:manipulation}
.c{fill:var(--land);stroke:var(--landB);stroke-width:.5;vector-effect:non-scaling-stroke}
.c.hit{fill:var(--hit);cursor:pointer}.c.hit:hover{fill:var(--hitH)}.c.on{fill:var(--sel)}
.grat{fill:none;stroke:#bcd8ec;stroke-width:.6;vector-effect:non-scaling-stroke}
.pin{cursor:pointer}.pin rect.b{fill:#fff;stroke:#6e9a73;stroke-width:1.6}
.pin:hover rect.b,.pin:focus rect.b{stroke:var(--acc);stroke-width:2.4}
.pin.on rect.b{stroke:var(--acc);stroke-width:3}
.pin .ck{display:none}.pin.seen .ck{display:block}
.pin:focus{outline:none}
.hint{position:absolute;left:12px;bottom:10px;background:rgba(255,255,255,.9);border-radius:8px;padding:4px 10px;font-size:12px;color:var(--sub);pointer-events:none}
.card{margin-top:12px;background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden}
.card .bar{height:28px;background:var(--term);display:flex;align-items:center;gap:6px;padding:0 12px;color:#9fb3c8;font:500 12px var(--mono)}
.card .bar i{width:10px;height:10px;border-radius:50%;display:inline-block}
.card .bar span{margin-left:6px;flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.card .bar button{background:transparent;border:0;color:#cfe4f6;font:700 13px var(--mono);cursor:pointer;padding:2px 8px;border-radius:6px}
.card .bar button:hover{background:#2c3a47}
.in{padding:14px 18px 16px}
.empty{color:var(--sub);font-size:14.5px;padding:18px;text-align:center}
.head{display:flex;gap:14px;align-items:center}
.flag{position:relative;width:64px;height:44px;border-radius:6px;box-shadow:0 0 0 1px var(--line);flex:none;background:#eef3f7;
 display:flex;align-items:center;justify-content:center;font:700 15px var(--mono);color:var(--accD);overflow:hidden}
.flag img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.cn{font:800 20px var(--mono);margin:0}.cn small{font:500 13px var(--f);color:var(--sub);margin-left:6px}
.story{display:inline-block;background:#fff4d1;color:#8a6400;border-radius:999px;padding:1px 9px;font-size:12px;font-weight:700;margin-top:3px}
.hello{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:12px 0 4px;padding:10px 14px;background:var(--accL);border-radius:12px}
.hello b{font-size:30px;line-height:1.2;color:var(--accD)}
.hello .rm{font:500 14px var(--mono);color:var(--sub)}
.sec{margin-top:10px}
.lbl{font:700 12px var(--mono);color:var(--grnD);margin-bottom:2px}
.txt{font-size:15.5px;line-height:1.6}
.ko{display:none;font-size:14px;line-height:1.55;color:var(--sub);margin-top:2px}
.show-ko .ko{display:block}
.say{border:1px solid var(--line);background:#fff;border-radius:999px;padding:3px 11px;font-size:13px;font-weight:700;cursor:pointer;color:var(--accD);margin:4px 6px 0 0}
.say:hover{background:var(--accL);border-color:var(--acc)}.say.playing{background:var(--acc);color:#fff;border-color:var(--acc)}
.note{font-size:12px;color:#9a6b00;margin-top:4px;min-height:1em}
@media (max-width:560px){.chip{padding:4px 10px;font-size:12.5px}.hello b{font-size:24px}.cn{font-size:17px}.txt{font-size:14.5px}}
@media (prefers-reduced-motion:reduce){*{transition:none !important}}
</style></head><body>
<div id="app">
 <div class="top">
  <div class="chips" id="chips"></div>
  <label class="sw"><input type="checkbox" id="ko"> 한국어 해석</label>
  <span class="visit" id="visit"></span>
 </div>
 <div class="frame"><svg id="map" viewBox="0 0 1000 520" role="img" aria-label="World map with greeting flags"></svg>
  <div class="hint" id="hint">Tap a flag · 국기를 눌러 보세요</div></div>
 <div class="card" id="card"><div class="bar"><i style="background:#e8515c"></i><i style="background:#f5c04a"></i><i style="background:#5cc96a"></i>
   <span id="fn">~/greetings $ open --country</span>
   <button id="prev" title="Previous country">◀</button><button id="rand" title="Random country">🎲</button><button id="next" title="Next country">▶</button></div>
  <div class="in" id="body"><div class="empty">👆 Tap a flag on the map to see how people say hello there.<br>
   <span class="ko" style="margin-top:4px">지도 위 국기를 누르면 그 나라의 인사말과 인사 방법을 볼 수 있어요.</span></div></div>
 </div>
</div>
<script>
const D = __DATA__;
const NS = "http://www.w3.org/2000/svg";
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const map = $("map"), items = D.items;
map.setAttribute("viewBox", `0 0 ${D.W} ${D.H}`);
const byNum = {}; items.forEach((g, i) => byNum[g.num] = i);
let view = [0, 0, D.W, D.H], cur = -1, seen = new Set();
try { (JSON.parse(sessionStorage.getItem("hw_seen") || "[]")).forEach(i => seen.add(i)); } catch (e) {}

/* 경위선 + 나라 */
const g0 = document.createElementNS(NS, "g"); map.appendChild(g0);
const gl = document.createElementNS(NS, "g"); map.appendChild(gl);
D.countries.forEach(([id, name, d]) => {
  const p = document.createElementNS(NS, "path"); p.setAttribute("d", d);
  const k = byNum[id];
  p.setAttribute("class", "c" + (k !== undefined ? " hit" : ""));
  const t = document.createElementNS(NS, "title"); t.textContent = k !== undefined ? items[k].en : name; p.appendChild(t);
  if (k !== undefined) { p.dataset.k = k; p.addEventListener("click", () => open(k)); }
  g0.appendChild(p);
});
/* 핀 (국기) */
const pins = [];
items.forEach((g, k) => {
  const a = document.createElementNS(NS, "g"); a.setAttribute("class", "pin"); a.setAttribute("tabindex", "0");
  a.setAttribute("role", "button"); a.setAttribute("aria-label", g.en);
  a.innerHTML = `<rect class="b" x="-17" y="-13" width="34" height="26" rx="7" filter="url(#sh)"/>
    <text x="0" y="3.5" font-size="10" font-weight="700" text-anchor="middle" fill="#135a92" font-family="monospace">${g.iso.toUpperCase()}</text>
    <image href="https://flagcdn.com/w80/${g.iso}.png" x="-12" y="-8.5" width="24" height="17" preserveAspectRatio="xMidYMid slice" onerror="this.remove()"/>
    ${g.story ? '<circle cx="15" cy="-11" r="5.5" fill="#f5b82e" stroke="#fff" stroke-width="1.5"/><text x="15" y="-8.6" font-size="7" text-anchor="middle" fill="#fff" font-weight="700">★</text>' : ''}
    <g class="ck"><circle cx="-15" cy="11" r="5.5" fill="#3a9f45" stroke="#fff" stroke-width="1.5"/><text x="-15" y="13.4" font-size="7" text-anchor="middle" fill="#fff" font-weight="700">✓</text></g>
    <title>${esc(g.en)} · ${esc(g.ko)}</title>`;
  a.addEventListener("click", () => open(k));
  a.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(k); } });
  gl.appendChild(a); pins.push(a);
});
const defs = document.createElementNS(NS, "defs");
defs.innerHTML = '<filter id="sh" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="1.5" stdDeviation="1.4" flood-color="#2b4a5e" flood-opacity=".3"/></filter>';
map.prepend(defs);

function placePins() {
  const px = (map.clientWidth || 730) / view[2];          // 화면 1px당 지도 단위
  const target = map.clientWidth < 520 ? 21 : 27;         // 화면에서 핀 너비(px)
  const s = target / 34 / px;
  pins.forEach((p, i) => p.setAttribute("transform", `translate(${items[i].x},${items[i].y}) scale(${s * (i === cur ? 1.3 : 1)})`));
}
function zoomTo(box) {
  const from = view.slice(), t0 = performance.now(), dur = matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 520;
  const step = now => {
    const t = dur ? Math.min(1, (now - t0) / dur) : 1, e = t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
    view = from.map((v, i) => v + (box[i] - v) * e);
    map.setAttribute("viewBox", view.join(" ")); placePins();
    if (t < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
/* 대륙 버튼 */
const REG = [["world", "🌍 World"], ["asia", "Asia"], ["europe", "Europe"], ["africa", "Africa"], ["americas", "Americas"], ["oceania", "Oceania"]];
REG.forEach(([k, label]) => {
  const b = document.createElement("button"); b.className = "chip"; b.textContent = label; b.dataset.r = k;
  b.setAttribute("aria-pressed", k === "world"); b.onclick = () => setRegion(k); $("chips").appendChild(b);
});
function setRegion(k) {
  document.querySelectorAll(".chip").forEach(c => c.setAttribute("aria-pressed", c.dataset.r === k));
  zoomTo(D.regions[k]);
}

/* 듣기 (TTS) */
let voices = [];
const loadV = () => { try { voices = speechSynthesis.getVoices(); } catch (e) {} };
loadV(); if (window.speechSynthesis) speechSynthesis.onvoiceschanged = loadV;
function voiceFor(lang) {
  const L = lang.toLowerCase(), base = L.split("-")[0];
  return voices.find(v => v.lang.toLowerCase().replace("_", "-") === L) || voices.find(v => v.lang.toLowerCase().startsWith(base));
}
function speak(text, lang, btn, fallback) {
  if (!window.speechSynthesis) { $("note").textContent = "This browser cannot read aloud. · 이 브라우저는 읽어 주기를 지원하지 않아요."; return; }
  speechSynthesis.cancel();
  let v = voiceFor(lang), say = text, useLang = lang;
  $("note").textContent = "";
  if (!v && fallback) {
    say = fallback; useLang = "en-US"; v = voiceFor("en-US");
    $("note").textContent = "No voice for this language on your device — reading the romanization. · 이 기기에 그 언어 음성이 없어 로마자로 읽어요.";
  }
  const u = new SpeechSynthesisUtterance(say); u.lang = useLang; if (v) u.voice = v; u.rate = .9;
  document.querySelectorAll(".say.playing").forEach(b => b.classList.remove("playing"));
  if (btn) { btn.classList.add("playing"); u.onend = u.onerror = () => btn.classList.remove("playing"); }
  speechSynthesis.speak(u);
}

/* 나라 카드 */
function open(k) {
  cur = k; const g = items[k];
  seen.add(k); try { sessionStorage.setItem("hw_seen", JSON.stringify([...seen])); } catch (e) {}
  document.querySelectorAll(".c.on").forEach(p => p.classList.remove("on"));
  document.querySelectorAll(`.c[data-k="${k}"]`).forEach(p => p.classList.add("on"));
  pins.forEach((p, i) => { p.classList.toggle("on", i === k); p.classList.toggle("seen", seen.has(i)); });
  gl.appendChild(pins[k]); placePins(); $("hint").style.display = "none";
  const roman = g.roman && g.roman !== g.hello ? `<span class="rm">${esc(g.roman)}</span>` : "";
  $("fn").textContent = `~/greetings $ open --country ${g.iso}`;
  $("body").innerHTML = `
   <div class="head"><span class="flag">${g.iso.toUpperCase()}<img src="https://flagcdn.com/w160/${g.iso}.png" alt="Flag of ${esc(g.en)}" onerror="this.remove()"></span>
    <div><p class="cn">${esc(g.en)}<small>${esc(g.ko)}</small></p>${g.story ? '<span class="story">★ In our Lesson 3 story · 교과서 이야기 속 나라</span>' : ""}</div></div>
   <div class="hello"><b lang="${g.lang}">${esc(g.hello)}</b>${roman}
    <button class="say" data-act="hello">🔊 Say it</button></div>
   <div class="sec"><div class="lbl">MEANING</div><div class="txt">${esc(g.mean_en)}</div><div class="ko">${esc(g.mean_ko)}</div>
    <button class="say" data-act="mean_en">🔊 Listen</button><button class="say ko-btn" data-act="mean_ko">🔊 한국어</button></div>
   <div class="sec"><div class="lbl">HOW PEOPLE GREET</div><div class="txt">${esc(g.how_en)}</div><div class="ko">${esc(g.how_ko)}</div>
    <button class="say" data-act="how_en">🔊 Listen</button><button class="say ko-btn" data-act="how_ko">🔊 한국어</button></div>
   <div class="note" id="note"></div>`;
  syncKo();
  $("body").querySelectorAll(".say").forEach(b => b.onclick = () => {
    const a = b.dataset.act;
    if (a === "hello") speak(g.hello.replace(/\s*\/\s*/g, ". "), g.lang, b, g.roman ? g.roman.replace(/\(.*?\)/g, "") : null);
    else if (a.endsWith("_ko")) speak(g[a], "ko-KR", b, null);
    else speak(g[a], "en-US", b, null);
  });
  updateVisit();
}
function syncKo() {
  const on = $("ko").checked;
  document.getElementById("app").classList.toggle("show-ko", on);
  document.querySelectorAll(".ko-btn").forEach(b => b.style.display = on ? "" : "none");
}
$("ko").onchange = syncKo;
function updateVisit() {
  $("visit").textContent = `✓ Visited ${seen.size}/${items.length}` + (seen.size === items.length ? " 🎉" : "");
}
$("prev").onclick = () => open(cur <= 0 ? items.length - 1 : cur - 1);
$("next").onclick = () => open(cur < 0 || cur >= items.length - 1 ? 0 : cur + 1);
$("rand").onclick = () => { let k; do { k = Math.floor(Math.random() * items.length); } while (k === cur && items.length > 1); open(k); };
pins.forEach((p, i) => p.classList.toggle("seen", seen.has(i)));
updateVisit(); syncKo(); placePins();
window.addEventListener("resize", placePins);
</script></body></html>"""

components.html(HTML.replace("__DATA__", json.dumps(data, ensure_ascii=False)), height=940, scrolling=False)
st.caption("Flags: flagcdn.com · Map: Natural Earth (public domain) · 듣기는 기기에 설치된 음성을 써요. "
           "그 언어 음성이 없으면 로마자 발음을 영어 음성으로 읽어 줘요.")
