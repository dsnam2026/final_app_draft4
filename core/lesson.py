"""Lesson 3 수업 내용 — 단어 · 지문(장면별 원문 + 문장별 한국어 해석) · 내용 확인 문제 · 문법.

선생님이 내용을 고치고 싶으면 이 파일만 수정하면 돼요.
  VOCAB[단계]    : 핵심 단어 (뜻 · 품사 · 관련 형태 · 유의어 · 반의어 · 지문 속 예문과 해석)
  PASSAGES[단계] : 지문 제목, 장면(원문 줄 · 해석 줄 · 확인 문제), 마무리 활동
  GRAMMAR[단계]  : 문법 2개씩 (설명 · 지문 속 예문 · 지문 표시 구절 · 연습 문제)
연습 문제 종류: mc(고르기) · type(빈칸 쓰기) · order(문장 배열)
"""


def W(w, k, pos, ex, ko, src, forms="", syn="", ant=""):
    return dict(w=w, k=k, pos=pos, ex=ex, ko=ko, src=src, forms=forms, syn=syn, ant=ant)


# ───────────────────────── 단어 ─────────────────────────
VOCAB = {
    "elementary": [
        W("country", "나라", "n", "Children from many countries are here.", "여러 나라에서 온 아이들이 여기 있어요.",
          "Scene 1", "countries (복수)", "nation, land"),
        W("shy", "수줍은", "adj", "He is very happy but a little shy.", "하준이는 아주 기쁘지만 조금 수줍어요.",
          "Scene 1", "shyness (수줍음)", "timid, quiet", "outgoing, confident"),
        W("meet", "만나다", "v", "Next, Hajun meets a girl from France.", "다음으로 하준이는 프랑스에서 온 여자아이를 만나요.",
          "Scene 3", "meets, met, meeting", "see, greet"),
        W("shake", "흔들다", "v", "In the USA, we shake hands.", "미국에서는 악수를 해요.",
          "Scene 2", "shakes, shook, shaken · shake hands (악수하다)", "move, wave"),
        W("hand", "손", "n", "Ethan gives his hand to Hajun.", "이선이 하준이에게 손을 내밀어요.",
          "Scene 2", "hands · handshake (악수)", "palm"),
        W("bow", "인사하다, 절하다", "v", "Hajun stands up and bows.", "하준이가 일어나서 고개 숙여 인사해요.",
          "Scene 6", "bows, bowed, bowing", "bend"),
        W("greet", "인사하다", "v", "In France, friends greet each other like this.", "프랑스에서는 친구끼리 이렇게 인사해요.",
          "Scene 3", "greets, greeted · greeting (인사)", "say hello, welcome"),
        W("surprised", "놀란", "adj", "Hajun is surprised.", "하준이는 깜짝 놀라요.",
          "Scene 3", "surprise (놀람), surprising (놀라운)", "amazed, shocked"),
        W("gently", "부드럽게", "adv", "Aroha gently touches her nose and forehead to Hajun’s.",
          "아로하가 자기 코와 이마를 하준이의 코와 이마에 부드럽게 대요.", "Scene 4", "gentle (부드러운)", "softly, carefully",
          "roughly"),
        W("touch", "만지다, 닿다", "v", "She touches her cheek to his cheek.", "클로에가 자기 볼을 하준이의 볼에 대요.",
          "Scene 3", "touches, touched", "feel, press"),
        W("respect", "존중", "n", "This is the wai. It shows respect.", "이게 '와이'야. 존중을 나타내.",
          "Scene 5", "respectful (예의 바른)", "honor", "disrespect"),
        W("together", "함께", "adv", "Everyone bows together.", "모두 함께 고개 숙여 인사해요.",
          "Scene 6", "", "with each other", "alone, apart"),
        W("interesting", "흥미로운", "adj", "“Wow! That’s interesting!” says Hajun.", "\"와! 그거 흥미롭다!\" 하고 하준이가 말해요.",
          "Scene 4", "interest (흥미), interested (흥미를 느끼는)", "fun, exciting", "boring"),
        W("smile", "미소 짓다", "v", "We say hello in different ways, but we can all smile!",
          "우리는 서로 다른 방법으로 인사하지만, 모두 웃을 수 있어!", "Scene 6", "smiles, smiled", "grin", "frown"),
        W("different", "다른", "adj", "We say hello in different ways, but we can all smile!",
          "우리는 서로 다른 방법으로 인사하지만, 모두 웃을 수 있어!", "Scene 6", "difference (차이)", "other", "same"),
    ],
    "middle": [
        W("international", "국제적인", "adj", "Today is the first day of the international Youth Camp.",
          "오늘은 국제 청소년 캠프의 첫날이에요.", "Scene 1", "nation (국가)", "global, worldwide", "local"),
        W("excited", "신이 난", "adj", "He is excited, but he is a little nervous, too.", "그는 신이 났지만 조금 긴장되기도 해요.",
          "Scene 1", "excite, exciting (신나는)", "thrilled, happy", "bored"),
        W("nervous", "긴장한", "adj", "He is excited, but he is a little nervous, too.", "그는 신이 났지만 조금 긴장되기도 해요.",
          "Scene 1", "nervously (긴장해서)", "worried, anxious", "calm, relaxed"),
        W("different", "다른", "adj", "He has never met so many people from different countries before.",
          "그는 전에 이렇게 다양한 나라에서 온 많은 사람들을 만나 본 적이 없어요.", "Scene 1", "difference (차이)", "various",
          "same, similar"),
        W("handshake", "악수", "n", "A handshake is often used when people meet for the first time.",
          "악수는 사람들이 처음 만날 때 자주 쓰여요.", "Scene 2", "shake hands (악수하다)", ""),
        W("hold out", "내밀다", "v", "Ethan holds out his hand.", "이선이 손을 내밀어요.",
          "Scene 2", "holds out, held out", "extend, offer", "pull back"),
        W("lean in", "몸을 가까이 기울이다", "v",
          "But Chloé leans in and touches her cheek to his cheek, one side and then the other.",
          "그런데 클로에가 몸을 기울여 자기 볼을 하준이의 볼에 대요. 한쪽, 그리고 다른 쪽에도요.", "Scene 3",
          "leans in, leaned in", "move closer, bend toward", "lean back, step back"),
        W("gently", "부드럽게", "adv", "With Hajun’s permission, Aroha gently presses her nose and forehead to Hajun’s.",
          "하준이의 허락을 받고, 아로하는 자기 코와 이마를 하준이의 코와 이마에 부드럽게 맞대요.", "Scene 4",
          "gentle (부드러운)", "softly, carefully", "roughly"),
        W("greeting", "인사", "n", "This greeting is called la bise.", "이 인사는 '라 비즈'라고 불려.",
          "Scene 3", "greet (인사하다)", "hello, welcome"),
        W("permission", "허락", "n", "With Hajun’s permission, Aroha gently presses her nose and forehead to Hajun’s.",
          "하준이의 허락을 받고, 아로하는 자기 코와 이마를 하준이의 코와 이마에 부드럽게 맞대요.", "Scene 4",
          "permit (허락하다)", "approval, consent"),
        W("tradition", "전통", "n", "Aroha explains that the hongi has been a Māori tradition for many generations.",
          "아로하는 홍이가 여러 세대 동안 마오리족의 전통이었다고 설명해요.", "Scene 4", "traditional (전통적인)", "custom"),
        W("generation", "세대", "n", "Aroha explains that the hongi has been a Māori tradition for many generations.",
          "아로하는 홍이가 여러 세대 동안 마오리족의 전통이었다고 설명해요.", "Scene 4", "generations (복수)", "age, era"),
        W("connection", "연결, 유대", "n", "The hongi is used to welcome people and show a connection between them.",
          "홍이는 사람들을 환영하고 서로의 유대를 보여 주는 데 쓰여.", "Scene 4", "connect (연결하다)", "bond, link"),
        W("welcome", "환영하다", "v", "The hongi is used to welcome people and show a connection between them.",
          "홍이는 사람들을 환영하고 서로의 유대를 보여 주는 데 쓰여.", "Scene 4", "welcomed, welcoming", "greet, receive"),
        W("respect", "존중, 존경", "n", "Bowing is often used to show respect, too.",
          "고개 숙여 인사하는 것도 존중을 나타낼 때 자주 쓰여.", "Scene 6", "respectful (예의 바른)", "honor", "disrespect"),
    ],
    "high": [
        W("various", "다양한", "adj", "The International Youth Camp brought together teenagers from various parts of the world to "
          "exchange cultural experiences and develop friendships.",
          "국제 청소년 캠프에는 문화 경험을 나누고 우정을 쌓기 위해 세계 여러 지역의 십 대들이 모였다.", "Scene 1",
          "vary (다르다), variety (다양성)", "different, diverse", "same, uniform"),
        W("participant", "참가자", "n", "Among the participants was Hajun, a student from South Korea, who was both excited and "
          "nervous about meeting people from different cultural backgrounds.",
          "참가자 중에는 한국에서 온 학생 하준이가 있었는데, 그는 다양한 문화적 배경을 가진 사람들을 만난다는 생각에 설레면서도 긴장했다.",
          "Scene 1", "participate (참가하다), participation", "member, attendee", "spectator"),
        W("cultural", "문화적인", "adj", "Ethan quickly recognized the cultural difference and explained that shaking hands was "
          "a common way of greeting someone in the United States, particularly when meeting for the first time.",
          "이선은 문화 차이를 재빨리 알아차리고, 미국에서는 특히 처음 만날 때 악수가 흔한 인사 방법이라고 설명했다.",
          "Scene 2", "culture (문화), culturally", ""),
        W("background", "배경", "n", "Among the participants was Hajun, a student from South Korea, who was both excited and "
          "nervous about meeting people from different cultural backgrounds.",
          "참가자 중에는 한국에서 온 학생 하준이가 있었는데, 그는 다양한 문화적 배경을 가진 사람들을 만난다는 생각에 설레면서도 긴장했다.",
          "Scene 1", "backgrounds (복수)", "origin, history"),
        W("communicate", "의사소통하다", "v", "Although he had studied English for years, he was unsure whether he would be able to "
          "communicate comfortably with people whose customs were different from his own.",
          "수년간 영어를 공부해 왔지만, 자신과 관습이 다른 사람들과 편안하게 의사소통할 수 있을지 확신이 서지 않았다.", "Scene 1",
          "communication (의사소통)", "talk, interact"),
        W("comfortably", "편안하게", "adv", "Although he had studied English for years, he was unsure whether he would be able to "
          "communicate comfortably with people whose customs were different from his own.",
          "수년간 영어를 공부해 왔지만, 자신과 관습이 다른 사람들과 편안하게 의사소통할 수 있을지 확신이 서지 않았다.", "Scene 1",
          "comfortable (편안한), comfort (편안함)", "easily, at ease", "uncomfortably"),
        W("custom", "관습", "n", "Interested in the custom, the other campers decided to try it themselves.",
          "그 관습에 흥미를 느낀 다른 참가자들은 직접 해 보기로 했다.", "Scene 6", "customs (복수), customary (관례적인)",
          "tradition, practice"),
        W("encounter", "마주치다", "v", "Later, Hajun encountered Chloé, a girl from France.",
          "나중에 하준이는 프랑스에서 온 소녀 클로에를 마주쳤다.", "Scene 3", "encountered", "meet, come across", "avoid"),
        W("gesture", "몸짓, 제스처", "n", "This experience made Hajun realize that even an ordinary gesture, such as extending one's "
          "hand, could carry different meanings depending on the culture.",
          "이 경험으로 하준이는 손을 내미는 것 같은 평범한 몸짓조차 문화에 따라 다른 의미를 지닐 수 있다는 것을 깨달았다.", "Scene 2",
          "gestures (복수)", "motion, movement"),
        W("traditional", "전통적인", "adj", "Aroha then introduced him to the hongi, a traditional Māori greeting in which two "
          "people gently press their noses and foreheads together.",
          "그러자 아로하는 두 사람이 코와 이마를 부드럽게 맞대는 마오리족의 전통 인사인 홍이를 소개해 주었다.", "Scene 4",
          "tradition (전통), traditionally", "customary, classic", "modern"),
        W("symbolize", "상징하다", "v", "According to Aroha, the hongi symbolizes the sharing of breath and represents a deep "
          "connection between individuals.",
          "아로하에 따르면 홍이는 숨을 나누는 것을 상징하며 사람들 사이의 깊은 유대를 나타낸다.", "Scene 4",
          "symbol (상징), symbolic (상징적인)", "represent, stand for"),
        W("unity", "통일, 화합", "n", "Through this greeting, people express a sense of unity and belonging that goes beyond "
          "spoken language.", "이 인사를 통해 사람들은 말을 넘어서는 화합과 소속감을 표현한다.", "Scene 4",
          "unite (하나가 되다), united", "harmony, togetherness", "division"),
        W("belonging", "소속감", "n", "Through this greeting, people express a sense of unity and belonging that goes beyond "
          "spoken language.", "이 인사를 통해 사람들은 말을 넘어서는 화합과 소속감을 표현한다.", "Scene 4",
          "belong (속하다)", "connection, acceptance", "isolation"),
        W("underlying", "내재된, 근본적인", "adj", "It also required an awareness of the cultural values underlying the gesture.",
          "그 몸짓에 담긴 문화적 가치에 대한 인식도 필요했다.", "Scene 5", "underlie (~의 기저를 이루다)", "basic, hidden",
          "surface"),
        W("awareness", "인식, 이해", "n", "It also required an awareness of the cultural values underlying the gesture.",
          "그 몸짓에 담긴 문화적 가치에 대한 인식도 필요했다.", "Scene 5", "aware (알고 있는)", "understanding, knowledge",
          "ignorance"),
        W("familiarity", "친숙함", "n", "Hajun began to understand that greetings were not merely physical gestures but also "
          "reflected the degree of familiarity and social relationships between individuals.",
          "하준이는 인사가 단순한 신체 동작이 아니라 사람들 사이의 친숙함의 정도와 사회적 관계도 반영한다는 것을 이해하기 시작했다.",
          "Scene 3", "familiar (친숙한)", "closeness, intimacy", "unfamiliarity"),
        W("reflect", "반영하다", "v", "In general, the gesture reflects the importance of respect and social relationships in "
          "Thai culture.", "대체로 이 몸짓은 태국 문화에서 존중과 사회적 관계가 얼마나 중요한지를 반영한다.", "Scene 5",
          "reflection (반영), reflective", "show, mirror"),
        W("establish", "형성하다, 확립하다", "v", "Although greetings differ from culture to culture, they share a common purpose: "
          "establishing connections between people.",
          "인사는 문화마다 다르지만, 사람들 사이에 유대를 형성한다는 공통된 목적을 가지고 있다.", "Scene 6",
          "establishment (설립)", "build, create", "destroy"),
        W("appreciate", "이해하고 가치를 인정하다", "v", "Hajun finally understood that cultural understanding begins when people "
          "become willing to look beyond unfamiliar behaviors and appreciate the meanings behind them.",
          "하준이는 마침내 사람들이 낯선 행동 너머를 보고 그 안에 담긴 의미를 이해하고 존중하려 할 때 문화적 이해가 시작된다는 것을 깨달았다.",
          "Scene 6", "appreciation (이해, 감사)", "value, respect", "ignore"),
        W("community", "공동체", "n", "Whether expressed through a handshake, a cheek greeting, or a bow, these gestures reveal "
          "the values and traditions of the communities to which people belong.",
          "악수로 표현되든, 볼 인사나 절로 표현되든, 이러한 몸짓은 사람들이 속한 공동체의 가치와 전통을 드러낸다.", "Scene 6",
          "communities (복수)", "society, group"),
    ],
}

# ───────────────────────── 지문 ─────────────────────────
GREET_ROWS = ["미국 (USA)", "프랑스 (France)", "뉴질랜드 (New Zealand)", "태국 (Thailand)", "한국 (Korea)"]
GREET_OPTS = ["악수 (handshake)", "볼 인사 (la bise)", "코·이마 맞대기 (hongi)", "두 손 모아 인사 (wai)", "고개 숙여 인사 (bow)"]
GREET_MATCH = dict(type="match", q="나라와 인사 방법을 알맞게 짝지어 보세요.", rows=GREET_ROWS, opts=GREET_OPTS,
                   answer=GREET_OPTS, why="미국-악수, 프랑스-라 비즈, 뉴질랜드-홍이, 태국-와이, 한국-고개 숙여 인사예요.")


def S(title, en, ko, q, opts, why, evidence):
    assert len(en) == len(ko), title
    return dict(title=title, en=en, ko=ko, q=dict(q=q, opts=opts, a=0, why=why, evidence=evidence))


PASSAGES = {
    "elementary": dict(
        title="Hello Around the World",
        intro="하준이가 국제 캠프에서 여러 나라 친구들을 만나 서로 다른 인사 방법을 배우는 이야기예요.",
        before="읽기 전에 생각해 봐요: 여러분은 처음 만난 친구에게 어떻게 인사하나요? 다른 나라 사람들은 어떻게 인사할까요?",
        scenes=[
            S("Scene 1. 캠프 첫날",
              ["Today is the first day of the Youth Camp. Children from many countries are here. Hajun is from Korea. "
               "He is very happy but a little shy.",
               "“Wow! So many new friends!” he says."],
              ["오늘은 청소년 캠프 첫날이에요. 여러 나라에서 온 아이들이 여기 있어요. 하준이는 한국에서 왔어요. 하준이는 아주 기쁘지만 조금 수줍어요.",
               "\"와! 새 친구가 정말 많다!\" 하고 하준이가 말해요."],
              "하준이는 지금 어떤 기분인가요?", ["아주 기쁘지만 조금 수줍다", "슬프고 화가 난다", "피곤하고 졸리다"],
              "He is very happy but a little shy. — 기쁘지만(happy) 수줍어요(shy).", "He is very happy but a little shy."),
            S("Scene 2. 미국: 악수",
              ["A boy comes to Hajun.",
               "“Hello! My name is Ethan. I’m from the USA.”",
               "“Nice to meet you!” says Hajun.",
               "Ethan gives his hand to Hajun. Hajun bows.",
               "Ethan says, “In the USA, we shake hands.”",
               "“Oh! I see!” says Hajun. He shakes Ethan’s hand."],
              ["한 남자아이가 하준이에게 와요.",
               "\"안녕! 내 이름은 이선이야. 나는 미국에서 왔어.\"",
               "\"만나서 반가워!\" 하고 하준이가 말해요.",
               "이선이 하준이에게 손을 내밀어요. 하준이는 고개 숙여 인사해요.",
               "이선이 말해요. \"미국에서는 악수를 해.\"",
               "\"아! 그렇구나!\" 하고 하준이가 말해요. 하준이는 이선과 악수해요."],
              "미국에서 처음 만난 사람과 하는 인사는 무엇인가요?", ["악수하기", "볼 맞대기", "코 맞대기"],
              "In the USA, we shake hands. — 미국에서는 악수를 해요.", "In the USA, we shake hands."),
            S("Scene 3. 프랑스: 볼 인사",
              ["Next, Hajun meets a girl from France.",
               "“Hi! I’m Chloé.”",
               "Hajun holds out his hand. But Chloé gives him a cheek greeting. She touches her cheek to his cheek.",
               "Hajun is surprised.",
               "Chloé says, “It’s okay! In France, friends greet each other like this. It’s called la bise.”",
               "“Oh, really?” says Hajun."],
              ["다음으로 하준이는 프랑스에서 온 여자아이를 만나요.",
               "\"안녕! 나는 클로에야.\"",
               "하준이가 손을 내밀어요. 그런데 클로에는 볼 인사를 해요. 클로에가 자기 볼을 하준이의 볼에 대요.",
               "하준이는 깜짝 놀라요.",
               "클로에가 말해요. \"괜찮아! 프랑스에서는 친구끼리 이렇게 인사해. '라 비즈'라고 불러.\"",
               "\"아, 정말?\" 하고 하준이가 말해요."],
              "클로에가 볼 인사를 했을 때 하준이는 어땠나요?", ["깜짝 놀랐다", "화가 났다", "울었다"],
              "Hajun is surprised. — surprised는 '놀란'이라는 뜻이에요.", "Hajun is surprised."),
            S("Scene 4. 뉴질랜드: 홍이",
              ["Then, a girl comes to Hajun.",
               "“Kia ora! I’m Aroha. I’m from New Zealand.”",
               "“What does Kia ora mean?” asks Hajun.",
               "“It means hello! Let’s try the hongi.”",
               "Aroha gently touches her nose and forehead to Hajun’s.",
               "“This is the hongi. It is a special Māori greeting.”",
               "“Wow! That’s interesting!” says Hajun."],
              ["그다음, 한 여자아이가 하준이에게 와요.",
               "\"키아 오라! 나는 아로하야. 뉴질랜드에서 왔어.\"",
               "\"'키아 오라'가 무슨 뜻이야?\" 하고 하준이가 물어요.",
               "\"'안녕'이라는 뜻이야! 홍이를 해 보자.\"",
               "아로하가 자기 코와 이마를 하준이의 코와 이마에 부드럽게 대요.",
               "\"이게 홍이야. 마오리족의 특별한 인사야.\"",
               "\"와! 그거 흥미롭다!\" 하고 하준이가 말해요."],
              "'Kia ora'는 무슨 뜻인가요?", ["안녕 (hello)", "고마워 (thank you)", "잘 가 (goodbye)"],
              "It means hello! — 'Kia ora'는 '안녕'이라는 뜻이에요.", "It means hello!"),
            S("Scene 5. 태국: 와이",
              ["Last, Hajun meets Ploy from Thailand.",
               "“Hello! I’m Ploy.”",
               "Ploy puts her hands together and bows.",
               "“This is the wai. It shows respect.”",
               "Hajun does the same.",
               "“Sawasdee!” he says.",
               "Ploy smiles."],
              ["마지막으로 하준이는 태국에서 온 플로이를 만나요.",
               "\"안녕! 나는 플로이야.\"",
               "플로이가 두 손을 모으고 고개를 숙여요.",
               "\"이게 '와이'야. 존중을 나타내.\"",
               "하준이도 똑같이 해요.",
               "\"사와디!\" 하고 하준이가 말해요.",
               "플로이가 미소 지어요."],
              "태국의 인사 '와이(wai)'는 무엇을 나타내나요?", ["존중 (respect)", "슬픔 (sadness)", "놀람 (surprise)"],
              "It shows respect. — 와이는 존중을 나타내요.", "It shows respect."),
            S("Scene 6. 캠프파이어",
              ["At night, the friends sit around a campfire.",
               "“Hajun, how do you say hello in Korea?” asks Ethan.",
               "Hajun stands up and bows.",
               "“We say ‘Annyeonghaseyo.’ We bow when we greet people.”",
               "“Let’s try it!” says Chloé.",
               "Everyone bows together.",
               "They laugh and have a good time.",
               "Hajun thinks, “We say hello in different ways, but we can all smile!”"],
              ["밤에 친구들이 캠프파이어 주위에 둘러앉아요.",
               "\"하준아, 한국에서는 어떻게 인사해?\" 하고 이선이 물어요.",
               "하준이가 일어나서 고개 숙여 인사해요.",
               "\"우리는 '안녕하세요'라고 말해. 사람들에게 인사할 때 고개를 숙여.\"",
               "\"우리도 해 보자!\" 하고 클로에가 말해요.",
               "모두 함께 고개 숙여 인사해요.",
               "친구들은 웃으며 즐거운 시간을 보내요.",
               "하준이는 생각해요. \"우리는 서로 다른 방법으로 인사하지만, 모두 웃을 수 있어!\""],
              "하준이가 마지막에 깨달은 것은 무엇인가요?",
              ["인사 방법은 달라도 모두 웃을 수 있다", "한국 인사가 가장 좋다", "인사는 꼭 악수로 해야 한다"],
              "We say hello in different ways, but we can all smile!",
              "We say hello in different ways, but we can all smile!"),
        ],
        final=[GREET_MATCH,
               dict(type="mc", q="이 이야기가 가장 전하고 싶은 말은 무엇인가요?",
                    opts=["나라마다 인사 방법은 달라도 웃으며 친구가 될 수 있다", "캠프파이어는 위험하다", "외국 친구를 사귀는 것은 어렵다"],
                    a=0, why="마지막 문장 'We say hello in different ways, but we can all smile!'이 주제를 보여 줘요.")],
    ),
    "middle": dict(
        title="Hello Around the World",
        intro="국제 캠프에 간 하준이가 미국 · 프랑스 · 뉴질랜드 · 태국 친구에게서 인사 방법과 그 의미를 배우는 이야기예요.",
        before="Before you read: How do people greet each other in your country? Have you ever seen a greeting from another country?",
        scenes=[
            S("Scene 1. 캠프 첫날",
              ["Today is the first day of the international Youth Camp. Kids from many countries are here. Hajun is from "
               "Korea. He is excited, but he is a little nervous, too.",
               "He has never met so many people from different countries before.",
               "“So many new friends!” he says."],
              ["오늘은 국제 청소년 캠프의 첫날이에요. 여러 나라에서 온 아이들이 여기 있어요. 하준이는 한국에서 왔어요. 그는 신이 났지만 조금 긴장되기도 해요.",
               "그는 전에 이렇게 다양한 나라에서 온 많은 사람들을 만나 본 적이 없어요.",
               "\"새 친구가 정말 많다!\" 하고 그가 말해요."],
              "How does Hajun feel on the first day?", ["Excited but a little nervous", "Bored and tired", "Angry and sad"],
              "He is excited, but he is a little nervous, too.", "He is excited, but he is a little nervous, too."),
            S("Scene 2. 미국: 악수 (Handshake)",
              ["A tall boy walks to Hajun.",
               "“Hi, I’m Ethan. I’m from the USA. Nice to meet you.”",
               "Ethan holds out his hand. But Hajun bows. Ethan smiles.",
               "“In the USA, we shake hands. A handshake is often used when people meet for the first time.”",
               "“Oh, I see!” Hajun shakes Ethan’s hand.",
               "“Now I have learned a new way to say hello!” Hajun says."],
              ["키 큰 남자아이가 하준이에게 걸어와요.",
               "\"안녕, 나는 이선이야. 미국에서 왔어. 만나서 반가워.\"",
               "이선이 손을 내밀어요. 하지만 하준이는 고개 숙여 인사해요. 이선이 웃어요.",
               "\"미국에서는 악수를 해. 악수는 사람들이 처음 만날 때 자주 쓰여.\"",
               "\"아, 그렇구나!\" 하준이가 이선과 악수해요.",
               "\"이제 인사하는 새로운 방법을 하나 배웠어!\" 하고 하준이가 말해요."],
              "When is a handshake often used in the USA?",
              ["When people meet for the first time", "When people say goodbye at night", "When people eat dinner"],
              "A handshake is often used when people meet for the first time.",
              "A handshake is often used when people meet for the first time."),
            S("Scene 3. 프랑스: 볼 인사 (La Bise)",
              ["Next, Hajun meets Chloé from France. This time, Hajun holds out his hand. But Chloé leans in and touches her "
               "cheek to his cheek, one side and then the other.",
               "Hajun’s face turns red.",
               "Chloé smiles. “Don’t worry! In France, some friends greet each other like this. This greeting is called la bise.”",
               "“Have you ever tried this greeting before?” Chloé asks.",
               "“No, I haven’t. This is my first time!” Hajun answers."],
              ["다음으로 하준이는 프랑스에서 온 클로에를 만나요. 이번에는 하준이가 손을 내밀어요. 그런데 클로에가 몸을 기울여 자기 볼을 하준이의 볼에 대요. 한쪽, 그리고 다른 쪽에도요.",
               "하준이의 얼굴이 빨개져요.",
               "클로에가 웃어요. \"걱정하지 마! 프랑스에서는 친구끼리 이렇게 인사하기도 해. 이 인사는 '라 비즈'라고 불려.\"",
               "\"전에 이런 인사를 해 본 적 있어?\" 하고 클로에가 물어요.",
               "\"아니, 없어. 이번이 처음이야!\" 하고 하준이가 대답해요."],
              "Why does Hajun’s face turn red?",
              ["Chloé touches her cheek to his cheek.", "He is very hot from the sun.", "He forgets Chloé’s name."],
              "Chloé leans in and touches her cheek to his cheek — 처음 해 보는 볼 인사라서 얼굴이 빨개졌어요.",
              "But Chloé leans in and touches her cheek to his cheek, one side and then the other."),
            S("Scene 4. 뉴질랜드: 홍이 (Hongi)",
              ["Then a girl from New Zealand comes over.",
               "“Kia ora! I’m Aroha. I’m Māori.”",
               "“Kia ora? What does that mean?” Hajun asks.",
               "“It means hello. Let me show you the hongi.”",
               "Aroha explains that the hongi has been a Māori tradition for many generations.",
               "With Hajun’s permission, Aroha gently presses her nose and forehead to Hajun’s.",
               "“We share our breath. The hongi is used to welcome people and show a connection between them.”"],
              ["그다음 뉴질랜드에서 온 여자아이가 다가와요.",
               "\"키아 오라! 나는 아로하야. 나는 마오리족이야.\"",
               "\"키아 오라? 그게 무슨 뜻이야?\" 하고 하준이가 물어요.",
               "\"'안녕'이라는 뜻이야. 홍이를 보여 줄게.\"",
               "아로하는 홍이가 여러 세대 동안 마오리족의 전통이었다고 설명해요.",
               "하준이의 허락을 받고, 아로하는 자기 코와 이마를 하준이의 코와 이마에 부드럽게 맞대요.",
               "\"우리는 숨을 나눠. 홍이는 사람들을 환영하고 서로의 유대를 보여 주는 데 쓰여.\""],
              "What does Aroha do before the hongi?",
              ["She gets Hajun’s permission.", "She shakes his hand.", "She gives him a present."],
              "With Hajun’s permission — 하준이의 허락을 받은 뒤에 홍이를 해요.",
              "With Hajun’s permission, Aroha gently presses her nose and forehead to Hajun’s."),
            S("Scene 5. 태국: 와이 (Wai)",
              ["Last, Hajun meets Ploy from Thailand. Ploy puts her hands together and bows a little.",
               "“Sawasdee! This greeting is called the wai. It shows respect.”",
               "“The wai is used to greet people and show respect in Thailand,” Ploy explains.",
               "Hajun puts his hands together, too.",
               "“Sawasdee! I have just learned another way to say hello!”"],
              ["마지막으로 하준이는 태국에서 온 플로이를 만나요. 플로이는 두 손을 모으고 고개를 살짝 숙여요.",
               "\"사와디! 이 인사는 '와이'라고 불려. 존중을 나타내.\"",
               "\"와이는 태국에서 사람들에게 인사하고 존중을 나타내는 데 쓰여.\" 하고 플로이가 설명해요.",
               "하준이도 두 손을 모아요.",
               "\"사와디! 방금 또 다른 인사 방법을 배웠어!\""],
              "What does the wai show?", ["Respect", "Anger", "Surprise"],
              "It shows respect.", "It shows respect."),
            S("Scene 6. 캠프파이어 (Campfire)",
              ["That night, the friends sit around the campfire.",
               "“Hajun, how do you say hello in Korea?” Ethan asks.",
               "Hajun stands up and bows.",
               "“We say ‘Annyeonghaseyo.’ In Korea, we bow. Bowing is often used to show respect, too.”",
               "“Let’s try it!” says Chloé.",
               "Everyone bows together and laughs.",
               "“I have already learned four new ways to say hello today,” Hajun says happily.",
               "Hajun thinks, “Hello is different everywhere, but a smile is the same.”"],
              ["그날 밤, 친구들은 캠프파이어 주위에 둘러앉아요.",
               "\"하준아, 한국에서는 어떻게 인사해?\" 하고 이선이 물어요.",
               "하준이가 일어나서 고개 숙여 인사해요.",
               "\"우리는 '안녕하세요'라고 말해. 한국에서는 고개 숙여 인사해. 고개 숙여 인사하는 것도 존중을 나타낼 때 자주 쓰여.\"",
               "\"우리도 해 보자!\" 하고 클로에가 말해요.",
               "모두 함께 고개 숙여 인사하고 웃어요.",
               "\"오늘 벌써 새로운 인사 방법을 네 가지나 배웠어.\" 하고 하준이가 기쁘게 말해요.",
               "하준이는 생각해요. \"인사는 곳마다 다르지만, 미소는 똑같아.\""],
              "How many new ways to say hello has Hajun learned today?", ["Four", "Two", "Six"],
              "I have already learned four new ways to say hello today.",
              "“I have already learned four new ways to say hello today,” Hajun says happily."),
        ],
        final=[GREET_MATCH,
               dict(type="mc", q="What is the main message of the story?",
                    opts=["Hello is different everywhere, but a smile is the same.",
                          "Bowing is the best greeting in the world.", "Only Korean students go to the camp."],
                    a=0, why="마지막 문장 'Hello is different everywhere, but a smile is the same.'이 주제예요.")],
    ),
    "high": dict(
        title="Greetings Around the World: More Than Just Words",
        intro="하준이가 여러 나라의 인사를 경험하며, 인사가 단순한 몸짓이 아니라 문화적 가치와 사람 사이의 관계를 담고 있다는 것을 깨닫는 글이에요.",
        before="Before you read: Why do you think greetings differ from culture to culture? What can a greeting tell us about a "
               "community?",
        scenes=[
            S("Scene 1. 캠프 첫날",
              ["The International Youth Camp brought together teenagers from various parts of the world to exchange cultural "
               "experiences and develop friendships. Among the participants was Hajun, a student from South Korea, who was "
               "both excited and nervous about meeting people from different cultural backgrounds.",
               "As he looked around the crowded campsite, he wondered what he would discover during the program. Although he "
               "had studied English for years, he was unsure whether he would be able to communicate comfortably with people "
               "whose customs were different from his own."],
              ["국제 청소년 캠프에는 문화 경험을 나누고 우정을 쌓기 위해 세계 여러 지역의 십 대들이 모였다. 참가자 중에는 한국에서 온 학생 하준이가 있었는데, 그는 다양한 문화적 배경을 가진 사람들을 만난다는 생각에 설레면서도 긴장했다.",
               "붐비는 캠프장을 둘러보며 그는 이번 프로그램에서 무엇을 발견하게 될지 궁금했다. 수년간 영어를 공부해 왔지만, 자신과 관습이 다른 사람들과 편안하게 의사소통할 수 있을지 확신이 서지 않았다."],
              "Why was Hajun unsure at the beginning of the camp?",
              ["He did not know if he could communicate comfortably with people from different cultures.",
               "He had never studied English before.", "He did not want to make new friends."],
              "he was unsure whether he would be able to communicate comfortably with people whose customs were different",
              "Although he had studied English for years, he was unsure whether he would be able to communicate "
              "comfortably with people whose customs were different from his own."),
            S("Scene 2. 미국: 악수",
              ["While exploring the campsite, Hajun was approached by Ethan, a boy from the United States. With a friendly "
               "smile, Ethan introduced himself and extended his hand. Not knowing what to do, Hajun politely bowed instead.",
               "Ethan quickly recognized the cultural difference and explained that shaking hands was a common way of greeting "
               "someone in the United States, particularly when meeting for the first time. Hajun then shook his hand and "
               "thanked him for the explanation.",
               "This experience made Hajun realize that even an ordinary gesture, such as extending one's hand, could carry "
               "different meanings depending on the culture."],
              ["캠프장을 둘러보던 중 하준이에게 미국에서 온 이선이 다가왔다. 이선은 다정한 미소로 자신을 소개하며 손을 내밀었다. 어떻게 해야 할지 몰라서 하준이는 대신 공손하게 고개 숙여 인사했다.",
               "이선은 문화 차이를 재빨리 알아차리고, 미국에서는 특히 처음 만날 때 악수가 흔한 인사 방법이라고 설명했다. 그러자 하준이는 그와 악수하고 설명해 준 것에 고마워했다.",
               "이 경험으로 하준이는 손을 내미는 것 같은 평범한 몸짓조차 문화에 따라 다른 의미를 지닐 수 있다는 것을 깨달았다."],
              "What did Hajun learn from meeting Ethan?",
              ["An ordinary gesture can have different meanings in different cultures.",
               "Bowing is not polite in the United States.", "Americans never shake hands with strangers."],
              "even an ordinary gesture … could carry different meanings depending on the culture",
              "This experience made Hajun realize that even an ordinary gesture, such as extending one's hand, could carry "
              "different meanings depending on the culture."),
            S("Scene 3. 프랑스: 볼 인사",
              ["Later, Hajun encountered Chloé, a girl from France. Having learned from his previous experience, he immediately "
               "offered his hand. However, Chloé greeted him by gently touching her cheek to his, repeating the gesture on the "
               "opposite side.",
               "Taken by surprise, Hajun stepped back slightly. Chloé noticed his reaction and explained that the greeting was "
               "known as la bise, a traditional cheek greeting commonly exchanged among friends and family in France.",
               "She also pointed out that the number of cheek touches and the way the greeting was performed could differ "
               "according to the region and the relationship between the people involved.",
               "Hajun began to understand that greetings were not merely physical gestures but also reflected the degree of "
               "familiarity and social relationships between individuals."],
              ["나중에 하준이는 프랑스에서 온 소녀 클로에를 마주쳤다. 앞선 경험에서 배운 대로 그는 곧바로 손을 내밀었다. 그러나 클로에는 자신의 볼을 그의 볼에 살짝 대고, 반대쪽에도 같은 동작을 반복하며 인사했다.",
               "깜짝 놀란 하준이는 살짝 뒤로 물러섰다. 클로에는 그의 반응을 알아차리고, 그 인사가 프랑스에서 친구와 가족 사이에 흔히 나누는 전통적인 볼 인사인 '라 비즈'라고 설명했다.",
               "그녀는 또한 볼을 맞대는 횟수와 인사하는 방식이 지역과 사람들 사이의 관계에 따라 다를 수 있다고 덧붙였다.",
               "하준이는 인사가 단순한 신체 동작이 아니라 사람들 사이의 친숙함의 정도와 사회적 관계도 반영한다는 것을 이해하기 시작했다."],
              "According to Chloé, what can change the way la bise is done?",
              ["The region and the relationship between the people", "The weather and the time of day",
               "The size of the campsite"],
              "could differ according to the region and the relationship between the people involved",
              "She also pointed out that the number of cheek touches and the way the greeting was performed could differ "
              "according to the region and the relationship between the people involved."),
            S("Scene 4. 뉴질랜드: 홍이",
              ['As Hajun continued exploring the camp, he met Aroha, a girl from New Zealand who introduced herself as Māori. '
               'She greeted him with the expression "Kia ora," which is commonly used to mean hello in Māori.',
               "Curious about the unfamiliar expression, Hajun asked her about its meaning. Aroha then introduced him to the "
               "hongi, a traditional Māori greeting in which two people gently press their noses and foreheads together.",
               "According to Aroha, the hongi symbolizes the sharing of breath and represents a deep connection between "
               "individuals. Through this greeting, people express a sense of unity and belonging that goes beyond spoken "
               "language.",
               "Fascinated by its symbolic meaning, Hajun realized that a greeting could communicate cultural values that words "
               "alone might not fully express."],
              ["캠프장을 계속 둘러보던 하준이는 자신을 마오리족이라고 소개한 뉴질랜드 소녀 아로하를 만났다. 그녀는 마오리어로 흔히 '안녕'이라는 뜻으로 쓰이는 \"키아 오라\"라는 말로 그에게 인사했다.",
               "낯선 표현이 궁금해진 하준이는 그 뜻을 물었다. 그러자 아로하는 두 사람이 코와 이마를 부드럽게 맞대는 마오리족의 전통 인사인 홍이를 소개해 주었다.",
               "아로하에 따르면 홍이는 숨을 나누는 것을 상징하며 사람들 사이의 깊은 유대를 나타낸다. 이 인사를 통해 사람들은 말을 넘어서는 화합과 소속감을 표현한다.",
               "그 상징적인 의미에 매료된 하준이는 인사가 말만으로는 다 표현하지 못하는 문화적 가치를 전할 수 있다는 것을 깨달았다."],
              "What does the hongi symbolize?",
              ["The sharing of breath and a deep connection", "A competition between two people", "A formal goodbye"],
              "the hongi symbolizes the sharing of breath and represents a deep connection between individuals",
              "According to Aroha, the hongi symbolizes the sharing of breath and represents a deep connection between "
              "individuals."),
            S("Scene 5. 태국: 와이",
              ["Towards the end of the afternoon, Hajun met Ploy, a girl from Thailand. Instead of extending her hand, she "
               "placed her palms together in front of her chest and slightly lowered her head. She explained that this "
               "traditional gesture was called the wai.",
               "The wai is widely used in Thailand to greet others and show respect. However, the way it is performed varies "
               "depending on factors such as age and social status. In general, the gesture reflects the importance of respect "
               "and social relationships in Thai culture.",
               "After listening to her explanation, Hajun carefully imitated the gesture. He was beginning to recognize that "
               "understanding a foreign greeting required more than memorizing its name or learning how to perform it. It also "
               "required an awareness of the cultural values underlying the gesture."],
              ["오후가 끝나갈 무렵, 하준이는 태국에서 온 소녀 플로이를 만났다. 그녀는 손을 내미는 대신 가슴 앞에서 두 손바닥을 모으고 고개를 살짝 숙였다. 그녀는 이 전통적인 몸짓을 '와이'라고 부른다고 설명했다.",
               "와이는 태국에서 다른 사람에게 인사하고 존중을 나타내는 데 널리 쓰인다. 하지만 하는 방식은 나이나 사회적 지위 같은 요인에 따라 달라진다. 대체로 이 몸짓은 태국 문화에서 존중과 사회적 관계가 얼마나 중요한지를 반영한다.",
               "설명을 들은 뒤 하준이는 그 몸짓을 조심스럽게 따라 했다. 그는 외국의 인사를 이해하려면 이름을 외우거나 하는 법을 배우는 것 이상이 필요하다는 것을 깨닫기 시작했다. 그 몸짓에 담긴 문화적 가치에 대한 인식도 필요했다."],
              "What did Hajun realize about understanding a foreign greeting?",
              ["It requires awareness of the cultural values behind it.", "Memorizing its name is enough.",
               "It is impossible for foreigners."],
              "It also required an awareness of the cultural values underlying the gesture.",
              "It also required an awareness of the cultural values underlying the gesture."),
            S("Scene 6. 캠프파이어",
              ['That evening, the campers gathered around a campfire and shared stories about their countries. When Ethan '
               'asked how people greeted one another in Korea, Hajun demonstrated a polite bow and introduced the expression '
               '"Annyeonghaseyo."',
               "He explained that bowing was commonly used in Korea to express respect, particularly when greeting older people "
               "or those in higher social positions. Interested in the custom, the other campers decided to try it themselves.",
               "As everyone exchanged greetings and imitated one another's gestures, the campsite was filled with laughter. "
               "Looking at his new friends, Hajun reflected on what he had learned throughout the day.",
               "Although greetings differ from culture to culture, they share a common purpose: establishing connections "
               "between people. Whether expressed through a handshake, a cheek greeting, or a bow, these gestures reveal the "
               "values and traditions of the communities to which people belong.",
               "Hajun finally understood that cultural understanding begins when people become willing to look beyond "
               "unfamiliar behaviors and appreciate the meanings behind them."],
              ["그날 저녁, 캠프 참가자들은 캠프파이어 주위에 모여 자기 나라에 관한 이야기를 나눴다. 이선이 한국에서는 서로 어떻게 인사하는지 묻자, 하준이는 공손하게 고개 숙여 인사하는 모습을 보여 주며 \"안녕하세요\"라는 표현을 소개했다.",
               "그는 한국에서는 특히 어른이나 사회적으로 높은 위치에 있는 사람에게 인사할 때 존중을 표현하기 위해 고개 숙여 인사하는 것이 일반적이라고 설명했다. 그 관습에 흥미를 느낀 다른 참가자들은 직접 해 보기로 했다.",
               "모두가 인사를 주고받으며 서로의 몸짓을 따라 하자 캠프장은 웃음소리로 가득 찼다. 새 친구들을 바라보며 하준이는 그날 배운 것을 되돌아보았다.",
               "인사는 문화마다 다르지만, 사람들 사이에 유대를 형성한다는 공통된 목적을 가지고 있다. 악수로 표현되든, 볼 인사나 절로 표현되든, 이러한 몸짓은 사람들이 속한 공동체의 가치와 전통을 드러낸다.",
               "하준이는 마침내 사람들이 낯선 행동 너머를 보고 그 안에 담긴 의미를 이해하고 존중하려 할 때 문화적 이해가 시작된다는 것을 깨달았다."],
              "What common purpose do all greetings share?",
              ["Establishing connections between people", "Showing who is the strongest", "Ending a conversation quickly"],
              "they share a common purpose: establishing connections between people",
              "Although greetings differ from culture to culture, they share a common purpose: establishing connections "
              "between people."),
        ],
        final=[GREET_MATCH,
               dict(type="mc", q="Which best expresses the main idea of the passage?",
                    opts=["Greetings reveal cultural values and help connect people.", "How to shake hands correctly",
                          "Korean bowing is the most polite greeting in the world."],
                    a=0, why="마지막 두 문단: 인사는 공동체의 가치를 드러내고 사람 사이의 유대를 만든다는 것이 주제예요.")],
    ),
}

# ───────────────────────── 문법 ─────────────────────────
def mc(q, opts, why, a=0):
    return dict(type="mc", q=q, opts=opts, a=a, why=why)


def ty(q, answers, why, hint=""):
    return dict(type="type", q=q, answers=answers if isinstance(answers, list) else [answers], why=why, hint=hint)


def od(chunks, why, q="단어 카드를 순서대로 눌러 문장을 완성하세요."):
    return dict(type="order", q=q, chunks=chunks, why=why)


GRAMMAR = {
    "elementary": [
        dict(id="3ps", name="3인칭 단수 현재", tag="he / she / it + 동사-s",
             summary="주어가 '나(I)·너(you)'가 아닌 한 사람이나 한 개(he, she, it, Hajun, Ploy …)일 때, 지금 하는 일을 말하는 동사 끝에 -s나 -es를 붙여요.",
             rule="""| 동사 모양 | 규칙 | 예 |
|---|---|---|
| 대부분 | + **s** | come → **comes**, say → **says**, smile → **smiles** |
| -s, -sh, -ch, -x, -o 로 끝남 | + **es** | touch → **touches**, do → **does**, go → **goes** |
| 자음 + y | y → **ies** | study → **studies**, try → **tries** |
| 특별한 동사 | have → **has** | Aroha **has** a special greeting. |

> ⚠ 주어가 **I, you, we, they** 또는 여러 명이면 -s를 붙이지 않아요. → They **sit** around a campfire.""",
             examples=["A boy **comes** to Hajun.", "Ethan **gives** his hand to Hajun.", "She **touches** her cheek to his cheek.",
                       "Hajun **does** the same.", "Ploy **smiles**.", "They **laugh** and **have** a good time. (복수 → 그대로)"],
             hl=["Hajun is surprised", "Hajun is", "He is", "he says", "A boy comes", "says Hajun", "Ethan gives", "Hajun bows",
                 "Ethan says", "He shakes", "Hajun meets", "Hajun holds out", "Chloé gives", "She touches", "Chloé says",
                 "a girl comes", "asks Hajun", "It means", "Aroha gently touches", "It is", "Ploy puts", "It shows",
                 "Hajun does", "Ploy smiles", "asks Ethan", "Hajun stands up and bows", "says Chloé", "Hajun thinks"],
             items=[
                 mc("Hajun ____ Ethan's hand.", ["shakes", "shake", "shaking"], "주어 Hajun은 한 사람(그) → shake + s = shakes."),
                 mc("Chloé ____ her cheek to his cheek.", ["touches", "touchs", "touch"], "touch는 -ch로 끝나서 -es를 붙여요 → touches."),
                 mc("They ____ around a campfire.", ["sit", "sits", "sites"], "They는 여러 명이라 동사에 -s를 붙이지 않아요."),
                 ty("Aroha ____ a special greeting. (have)", "has", "have는 3인칭 단수일 때 has가 돼요.", "have의 특별한 모양을 떠올려 봐요."),
                 ty("Hajun ____ the same. (do)", "does", "do는 -o로 끝나서 -es → does.", "-o로 끝나는 동사예요."),
                 ty("Ploy ____ . (smile)", "smiles", "Ploy는 한 사람 → smile + s = smiles.", "대부분의 동사는 -s만 붙여요."),
                 od(["Ethan", "comes", "from", "the USA."], "Ethan(한 사람) + comes(동사-s) + from the USA."),
                 od(["He", "shakes", "Ethan's", "hand."], "He + shakes + 목적어(Ethan's hand)."),
             ]),
        dict(id="wh", name="의문문 What / How", tag="What = 무엇 · How = 어떻게",
             summary="무엇인지 물을 때는 What, 방법이나 상태를 물을 때는 How로 질문을 시작해요.",
             rule="""| 묻는 것 | 의문사 | 예 |
|---|---|---|
| 뜻, 이름, 물건 (무엇) | **What** | **What** does *Kia ora* mean? — It means hello. |
| 방법 (어떻게) | **How** | **How** do you say hello in Korea? — We bow. |
| 상태 (어때) | **How** | **How** are you? — I'm fine. |

**어순:** 의문사 + **do / does** + 주어 + 동사원형 ?
- 주어가 he, she, it, 한 사람이면 **does**: What **does** *wai* mean?
- 주어가 I, you, we, they면 **do**: How **do** you greet friends?
- be동사 문장: What **is** your name? / How **are** you?""",
             examples=["“**What does** Kia ora **mean**?” asks Hajun.", "“Hajun, **how do** you **say** hello in Korea?” asks Ethan."],
             hl=["What does Kia ora mean?", "how do you say hello in Korea?"],
             items=[
                 mc("____ does Kia ora mean? — It means hello.", ["What", "How"], "뜻(무엇)을 묻고 있으니 What이에요."),
                 mc("____ do you say hello in Korea? — We bow and say “Annyeonghaseyo.”", ["How", "What"], "방법(어떻게)을 묻고 있으니 How예요."),
                 mc("What ____ “la bise” mean?", ["does", "do", "is"], "주어 la bise는 한 개(3인칭 단수) → does + 동사원형(mean)."),
                 mc("How ____ you greet friends in Thailand?", ["do", "does"], "주어가 you → do를 써요."),
                 ty("____ is your name? — My name is Ethan.", "What", "이름(무엇)을 물으니 What.", "이름을 묻고 있어요."),
                 ty("____ are you? — I'm fine, thank you.", "How", "상태(어때)를 물으니 How.", "기분이나 상태를 묻는 질문이에요."),
                 od(["What", "does", "wai", "mean?"], "What + does + 주어(wai) + 동사원형(mean)?"),
                 od(["How", "do", "you", "say", "hello?"], "How + do + 주어(you) + 동사원형(say) …?"),
             ]),
    ],
    "middle": [
        dict(id="pp", name="현재완료", tag="have / has + 과거분사",
             summary="과거에 일어난 일이 지금과 이어져 있을 때 have/has + 과거분사(p.p.)를 써요. 경험 · 완료 · 계속을 나타내요.",
             rule="""| 쓰임 | 자주 함께 쓰는 말 | 지문 속 예 |
|---|---|---|
| **경험** (~해 본 적 있다) | ever, never, before | He **has never met** so many people before. / **Have** you ever **tried** this greeting? |
| **완료** (막/이미 ~했다) | just, already, now | I **have just learned** another way. / I **have already learned** four new ways. |
| **계속** (~해 왔다) | for, since | The hongi **has been** a Māori tradition **for** many generations. |

- 주어가 he, she, it이면 **has**, 나머지는 **have**
- 부정문: have/has **not** (haven't / hasn't) + p.p. — No, I **haven't**.
- 의문문: **Have/Has** + 주어 + p.p. ? — **Have** you ever **tried** it?
- ⚠ yesterday, last year, ago처럼 '끝난 과거 시점'과는 함께 쓰지 않아요.""",
             examples=["He **has never met** so many people from different countries before.",
                       "“Now I **have learned** a new way to say hello!”", "“**Have** you ever **tried** this greeting before?” — “No, I **haven’t**.”",
                       "The hongi **has been** a Māori tradition for many generations.",
                       "“I **have just learned** another way to say hello!”", "“I **have already learned** four new ways to say hello today.”"],
             hl=["has never met", "have learned", "Have you ever tried", "haven’t", "has been", "have just learned",
                 "have already learned"],
             items=[
                 mc("Hajun ____ never met so many people before.", ["has", "have", "is"], "주어 Hajun(3인칭 단수) → has + p.p."),
                 mc("____ you ever tried la bise?", ["Have", "Did", "Has"], "경험을 묻는 현재완료 의문문: Have + 주어 + p.p.?"),
                 mc("The hongi has ____ a tradition for many generations.", ["been", "be", "was"], "has 다음에는 과거분사 → be의 p.p.는 been."),
                 mc("“I have just learned another way to say hello.”에서 현재완료의 쓰임은?", ["완료", "경험", "계속"],
                    "just(막)와 함께 '막 ~했다' → 완료예요."),
                 ty("I have already ____ four new ways to say hello. (learn)", ["learned", "learnt"], "have 다음에는 과거분사 learned.",
                    "have + 과거분사 모양이에요."),
                 ty("A: Have you ever tried the wai?  B: No, I ____ .", ["haven't", "have not", "haven’t"],
                    "Have you ~? 에 대한 부정 대답은 No, I haven't.", "have + not을 줄여 써 보세요."),
                 ty("Aroha ____ ____ in New Zealand since she was born. (live) — 두 단어", ["has lived"],
                    "since(~부터 계속) + 주어 Aroha → has lived.", "계속을 나타내요. has + 과거분사."),
                 od(["Have", "you", "ever", "met", "a Māori person?"], "Have + 주어 + ever + p.p. …? (경험 묻기)"),
                 od(["She", "has", "lived", "in France", "for ten years."], "주어 + has + p.p. + for ~ (계속)"),
             ]),
        dict(id="pv", name="수동태", tag="be동사 + 과거분사 (+ by …)",
             summary="'~이 …되다/불리다/쓰이다'처럼 동작을 받는 쪽이 주어일 때 be동사 + 과거분사(p.p.)를 써요.",
             rule="""**능동태 → 수동태 바꾸기**

| 능동태 | 수동태 |
|---|---|
| People **call** this greeting la bise. | This greeting **is called** la bise (by people). |
| People in Thailand **use** the wai. | The wai **is used** (by people in Thailand). |

1. 목적어 → 주어 자리로
2. 동사 → **be동사 + p.p.** (be동사는 주어의 수와 시제에 맞춰 is / are / was / were)
3. 원래 주어 → **by + 행위자** (people처럼 일반적인 사람이면 보통 생략)

- 자주 쓰는 표현: be **called** (~라고 불리다), be **used to** + 동사원형 (~하는 데 쓰이다), be **often used** (자주 쓰이다)""",
             examples=["A handshake **is often used** when people meet for the first time.", "This greeting **is called** la bise.",
                       "The hongi **is used** to welcome people.", "The wai **is used** to greet people and show respect in Thailand.",
                       "Bowing **is often used** to show respect, too."],
             hl=["is often used", "is called", "is used"],
             items=[
                 mc("This greeting ____ la bise.", ["is called", "calls", "is calling"], "인사가 '불리는' 것 → be + p.p. = is called."),
                 mc("The wai ____ to show respect in Thailand.", ["is used", "uses", "used"], "와이가 '쓰이는' 것 → is used."),
                 mc("Handshakes ____ in many countries.", ["are used", "is used", "use"], "주어 Handshakes는 복수 → are used."),
                 mc("People in Korea use bows. → 수동태로 알맞은 것은?",
                    ["Bows are used by people in Korea.", "Bows used people in Korea.", "Bows is using by people in Korea."],
                    "목적어 bows가 주어 → are used + by people in Korea."),
                 ty("The hongi ____ ____ a Māori greeting. (call) — 두 단어", ["is called"], "홍이가 '불리는' 것 → is called.",
                    "be동사 + 과거분사"),
                 ty("Many languages ____ spoken at the camp.", ["are"], "주어 Many languages는 복수 → are spoken.",
                    "주어가 복수예요."),
                 od(["The hongi", "is", "used", "to welcome people."], "주어 + is used + to 동사원형 (~하는 데 쓰이다)"),
                 od(["English", "is", "spoken", "at the camp."], "주어 + is + p.p.(spoken) + 장소"),
             ]),
    ],
    "high": [
        dict(id="rel", name="관계대명사", tag="who · which · whose · that · 전치사 + which",
             summary="두 문장을 이어 앞의 명사(선행사)를 뒤에서 자세히 설명할 때 관계대명사를 써요.",
             rule="""| 선행사 | 주격 | 소유격 | 목적격 |
|---|---|---|---|
| 사람 | **who** / that | **whose** | who(m) / that |
| 사물·동물 | **which** / that | **whose** (of which) | which / that |

- **전치사 + which**: 관계사절 안의 전치사를 앞으로 → a greeting **in which** two people press their noses (= the greeting, and two people press their noses **in** it)
- **계속적 용법 (, who / , which)**: 콤마 뒤에서 앞말에 정보를 덧붙여요. ⚠ 콤마 뒤에는 **that**을 쓸 수 없어요.
  → "Kia ora," **which** is commonly used to mean hello
- 관계사절의 동사는 **선행사**에 수를 맞춰요: a sense of unity and belonging **that goes** beyond …""",
             examples=["Among the participants was Hajun, a student from South Korea, **who** was both excited and nervous …",
                       "… people **whose** customs were different from his own.",
                       "… Aroha, a girl from New Zealand **who** introduced herself as Māori.",
                       "… the expression \"Kia ora,\" **which** is commonly used to mean hello in Māori.",
                       "… a traditional Māori greeting **in which** two people gently press their noses and foreheads together.",
                       "… a sense of unity and belonging **that** goes beyond spoken language.",
                       "… the values and traditions of the communities **to which** people belong."],
             hl=["who was both excited", "whose customs were", "who introduced herself", "which is commonly used",
                 "in which two people", "that goes beyond", "to which people belong"],
             items=[
                 mc("Hajun met Aroha, a girl ____ introduced herself as Māori.", ["who", "which", "whose"],
                    "선행사가 사람(a girl)이고 뒤에 동사(introduced)가 오는 주격 → who."),
                 mc("He talked with people ____ customs were different from his own.", ["whose", "who", "which"],
                    "'그 사람들의 관습' → 소유격 whose + 명사(customs)."),
                 mc("The hongi is a greeting ____ two people press their noses together.", ["in which", "which", "who"],
                    "두 사람이 그 인사 '안에서(in it)' 코를 맞댐 → in which + 완전한 문장."),
                 mc("She said “Kia ora,” ____ is commonly used to mean hello.", ["which", "that", "what"],
                    "콤마 뒤 계속적 용법에는 that을 쓸 수 없어요 → which."),
                 ty("Ploy is a girl. She comes from Thailand. → Ploy is a girl ____ comes from Thailand.", ["who", "that"],
                    "사람 선행사 + 주격 → who (that도 가능).", "선행사가 사람이에요."),
                 ty("These gestures reveal the values of the communities to ____ people belong.", ["which"],
                    "belong to the communities → 전치사 to + which.", "전치사 뒤에는 that을 쓸 수 없어요."),
                 od(["Hajun met Chloé,", "who", "greeted him", "with la bise."], "사람 선행사(Chloé) + , who (계속적 용법) + 동사"),
                 od(["It is", "a greeting", "that", "goes beyond words."], "선행사(a greeting) + that + 단수 동사(goes)"),
             ]),
        dict(id="part", name="분사구문", tag="(접속사 + 주어 +) 동사 → -ing / p.p.",
             summary="'~할 때, ~해서, ~하면서' 같은 부사절을 짧게 줄인 것이 분사구문이에요. 글을 간결하고 생생하게 만들어요.",
             rule="""**만드는 법** (부사절의 주어 = 주절의 주어일 때)
1. 접속사를 지운다 (뜻을 분명히 하고 싶으면 남겨도 돼요: **While** exploring …)
2. 같은 주어를 지운다
3. 동사를 **능동이면 -ing**, **수동이면 p.p.**로 (Being은 보통 생략)

| 종류 | 형태 | 지문 속 예 |
|---|---|---|
| 능동 | **-ing** | **Looking** at his new friends, Hajun reflected … |
| 수동 / 형용사 | **p.p.**, 형용사 | **Taken** by surprise, Hajun stepped back. / **Curious** about the expression, … |
| 부정 | **Not** + -ing | **Not knowing** what to do, Hajun bowed. |
| 먼저 일어난 일 | **Having** + p.p. | **Having learned** from his previous experience, he offered his hand. |
| 접속사 남김 | 접속사 + -ing | **While exploring** the campsite, … / **After listening** to her explanation, … |

- 뜻(때 · 이유 · 동시동작 · 양보)은 문맥으로 판단해요.""",
             examples=["**Not knowing** what to do, Hajun politely bowed instead.",
                       "**Having learned** from his previous experience, he immediately offered his hand.",
                       "**Taken** by surprise, Hajun stepped back slightly.",
                       "**Curious** about the unfamiliar expression, Hajun asked her about its meaning.",
                       "**Fascinated** by its symbolic meaning, Hajun realized …",
                       "**Interested** in the custom, the other campers decided to try it themselves.",
                       "**Looking** at his new friends, Hajun reflected on what he had learned throughout the day."],
             hl=["Not knowing what to do", "Having learned from his previous experience", "Taken by surprise",
                 "Curious about the unfamiliar expression", "Fascinated by its symbolic meaning", "Interested in the custom",
                 "Looking at his new friends", "While exploring the campsite", "After listening to her explanation",
                 "Whether expressed through a handshake"],
             items=[
                 mc("____ what to do, Hajun politely bowed.", ["Not knowing", "Knowing not", "Not known"],
                    "분사구문의 부정은 Not을 분사 앞에 → Not knowing."),
                 mc("____ by surprise, Hajun stepped back.", ["Taken", "Taking", "Having taking"],
                    "하준이가 놀라움에 '사로잡힌'(수동) → p.p. Taken."),
                 mc("____ from his previous experience, he offered his hand.", ["Having learned", "Learned", "Have learning"],
                    "배운 일이 손을 내민 것보다 먼저 → Having + p.p."),
                 mc("“Looking at his new friends, Hajun reflected on the day.” 분사구문의 뜻은?",
                    ["~하면서 (동시 동작)", "~에도 불구하고 (양보)", "만약 ~라면 (조건)"],
                    "친구들을 '바라보면서' 하루를 돌아봤어요 → 동시 동작."),
                 ty("Because he was fascinated by its meaning, Hajun asked more questions.\n→ ____ by its meaning, Hajun asked more questions.",
                    ["Fascinated", "Being fascinated"], "접속사·주어를 지우고 수동(was fascinated) → Fascinated.",
                    "Being은 보통 생략해요."),
                 ty("When she noticed his reaction, Chloé explained the greeting.\n→ ____ his reaction, Chloé explained the greeting.",
                    ["Noticing", "When noticing"], "능동(noticed) → -ing: Noticing.", "능동이면 -ing예요."),
                 od(["Interested", "in the custom,", "the campers", "tried it."], "형용사/p.p.로 시작하는 분사구문 + 주절"),
                 od(["Smiling", "brightly,", "Ploy", "greeted Hajun."], "능동 분사구문(-ing) + 주절 (동시 동작)"),
             ]),
    ],
}


def item_index():
    """문항 id → (단계, 종류, 설명)  (선생님 리포트에서 '많이 틀린 문항'을 보여 줄 때 사용)"""
    out = {}
    for st_, p in PASSAGES.items():
        for i, sc in enumerate(p["scenes"]):
            out[f"R:{st_}:{i}"] = (st_, "지문", f"{sc['title']} · {sc['q']['q']}")
        for j, f in enumerate(p["final"]):
            out[f"R:{st_}:f{j}"] = (st_, "지문", f"마무리 · {f['q']}")
    for st_, units in GRAMMAR.items():
        for u in units:
            for k, it in enumerate(u["items"]):
                label = it["q"] if it["type"] != "order" else "문장 배열: " + " ".join(it["chunks"])
                out[f"G:{st_}:{u['id']}:{k}"] = (st_, f"문법 · {u['name']}", label.split("\n")[0])
    return out
