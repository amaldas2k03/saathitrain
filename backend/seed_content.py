"""Synthetic course content (English + Hindi) for the demo seed.

Written for a training simulator. Not clinical guidance.
"""

from typing import Any


def L(en: str, hi: str) -> dict[str, str]:
    return {"en": en, "hi": hi}


def Q(prompt: dict, options: list[dict], correct: int, why: dict) -> dict[str, Any]:
    return {"prompt": prompt, "options": options, "correct_index": correct, "explanation": why}


MODULES: list[dict[str, Any]] = [
    {
        "slug": "foundations-of-listening",
        "title": L("Foundations of Listening", "सुनने की बुनियाद"),
        "description": L(
            "Why listening comes before advice, and how to show you are listening.",
            "सलाह से पहले सुनना क्यों ज़रूरी है, और कैसे दिखाएँ कि आप सुन रहे हैं।",
        ),
        "pass_threshold": 70,
        "lessons": [
            (
                L("Listening before fixing", "ठीक करने से पहले सुनना"),
                L(
                    "# Listening before fixing\n\nPeople often share a problem to be *heard*, "
                    "not fixed. Jumping to advice can make them feel rushed or judged.\n\n"
                    "- Let the person finish.\n- Notice feelings, not just facts.\n"
                    "- Hold back advice until you understand what matters to them.",
                    "# ठीक करने से पहले सुनना\n\nलोग अक्सर अपनी बात *सुने जाने* के लिए कहते "
                    "हैं, हल के लिए नहीं। जल्दी सलाह देने से उन्हें लग सकता है कि उन्हें जज किया "
                    "जा रहा है।\n\n- व्यक्ति को बात पूरी करने दें।\n- तथ्यों के साथ भावनाओं पर "
                    "भी ध्यान दें।\n- जब तक समझ न आए कि उनके लिए क्या ज़रूरी है, सलाह न दें।",
                ),
            ),
            (
                L("Reflecting feelings", "भावनाओं को दोहराना"),
                L(
                    '# Reflecting feelings\n\nA reflection names what you heard: *"It sounds '
                    "like you're worried about her exams.\"*\n\nGood reflections are short, "
                    'tentative ("it sounds like…") and about the person\'s feeling. If you get '
                    "it wrong, the person will correct you, and that is still progress.",
                    "# भावनाओं को दोहराना\n\nरिफ़्लेक्शन में आप वही कहते हैं जो आपने सुना: "
                    '*"लगता है आप उसकी परीक्षा को लेकर चिंतित हैं।"*\n\nअच्छे रिफ़्लेक्शन छोटे, '
                    'नरम ("ऐसा लगता है…") और भावना पर केंद्रित होते हैं। अगर आप गलत समझें, '
                    "तो व्यक्ति सुधार देगा, और यह भी आगे बढ़ना है।",
                ),
            ),
            (
                L("Open and closed questions", "खुले और बंद प्रश्न"),
                L(
                    '# Open and closed questions\n\nClosed questions get a yes or no: *"Do you '
                    'sleep well?"* Open questions invite a story: *"What are your nights '
                    'like?"*\n\nStart open. Use closed questions to check specific facts, '
                    'such as safety. Avoid leading questions like *"You\'re fine, right?"*',
                    '# खुले और बंद प्रश्न\n\nबंद प्रश्न का जवाब हाँ या ना होता है: *"क्या आप '
                    'ठीक से सोते हैं?"* खुला प्रश्न कहानी बुलाता है: *"आपकी रातें कैसी '
                    'गुज़रती हैं?"*\n\nखुले प्रश्न से शुरू करें। सुरक्षा जैसी ख़ास बातें जाँचने '
                    'के लिए बंद प्रश्न पूछें। *"आप ठीक हैं न?"* जैसे प्रश्नों से बचें।',
                ),
            ),
            (
                L("Silence and pacing", "चुप्पी और गति"),
                L(
                    "# Silence and pacing\n\nA short silence gives the person room to think "
                    "and often brings out what matters most. Resist filling every pause.\n\n"
                    "Match the person's pace. If they speak slowly about something painful, "
                    "slow down too.",
                    "# चुप्पी और गति\n\nथोड़ी देर की चुप्पी व्यक्ति को सोचने की जगह देती है "
                    "और अक्सर सबसे ज़रूरी बात सामने आती है। हर ठहराव को भरने की कोशिश न "
                    "करें।\n\nव्यक्ति की गति के साथ चलें। अगर वे किसी दुखद बात पर धीरे बोल "
                    "रहे हैं, तो आप भी धीमे हो जाएँ।",
                ),
            ),
            (
                L("Summarising", "सारांश देना"),
                L(
                    '# Summarising\n\nEvery few minutes, pull the threads together: *"So '
                    "there's the pressure at home, the exams, and you've stopped eating "
                    'properly. Did I get that right?"*\n\nA summary shows you were listening '
                    "and helps decide what to talk about next.",
                    '# सारांश देना\n\nकुछ मिनटों में बातों को जोड़ें: *"तो घर का दबाव है, '
                    'परीक्षाएँ हैं, और आपने ठीक से खाना छोड़ दिया है। क्या मैंने सही समझा?"*'
                    "\n\nसारांश दिखाता है कि आप सुन रहे थे और आगे किस बात पर बात करनी है, "
                    "यह तय करने में मदद करता है।",
                ),
            ),
        ],
        "questions": [
            Q(
                L(
                    "A client says they can't sleep. What is the best first response?",
                    "क्लाइंट कहता है कि उसे नींद नहीं आती। सबसे अच्छा पहला जवाब क्या है?",
                ),
                [
                    L("Suggest a sleep routine", "सोने की दिनचर्या सुझाएँ"),
                    L(
                        "Ask what has been on their mind at night",
                        "पूछें कि रात में उनके मन में क्या चलता है",
                    ),
                    L("Tell them it is normal", "कहें कि यह सामान्य है"),
                ],
                1,
                L(
                    "An open question invites them to share before you advise.",
                    "खुला प्रश्न सलाह से पहले उन्हें बात करने का मौका देता है।",
                ),
            ),
            Q(
                L("Which of these is a reflection?", "इनमें से रिफ़्लेक्शन कौन सा है?"),
                [
                    L("Why did you do that?", "आपने ऐसा क्यों किया?"),
                    L("You should talk to her.", "आपको उससे बात करनी चाहिए।"),
                    L("It sounds like you feel alone in this.", "लगता है आप इसमें अकेला महसूस कर रहे हैं।"),
                ],
                2,
                L("It names the feeling you heard.", "यह सुनी गई भावना को नाम देता है।"),
            ),
            Q(
                L("Listening well mainly means…", "अच्छी तरह सुनने का मुख्य अर्थ है…"),
                [
                    L("Waiting for your turn to speak", "बोलने की बारी का इंतज़ार"),
                    L("Understanding the person's experience", "व्यक्ति के अनुभव को समझना"),
                    L("Finding the solution quickly", "जल्दी हल ढूँढना"),
                ],
                1,
                L("The aim is understanding, not speed.", "लक्ष्य समझना है, जल्दी नहीं।"),
            ),
            Q(
                L("Which question is open?", "कौन सा प्रश्न खुला है?"),
                [
                    L("Are you sad?", "क्या आप दुखी हैं?"),
                    L("What has this week been like for you?", "यह हफ़्ता आपके लिए कैसा रहा?"),
                    L("You're coping, aren't you?", "आप संभाल रहे हैं न?"),
                ],
                1,
                L("It can't be answered with yes or no.", "इसका जवाब हाँ या ना में नहीं हो सकता।"),
            ),
            Q(
                L(
                    'Why is "You\'re fine, right?" a poor question?',
                    '"आप ठीक हैं न?" एक कमज़ोर प्रश्न क्यों है?',
                ),
                [
                    L("It is too long", "यह बहुत लंबा है"),
                    L(
                        "It leads the person towards one answer",
                        "यह व्यक्ति को एक ही जवाब की ओर ले जाता है",
                    ),
                    L("It is too personal", "यह बहुत निजी है"),
                ],
                1,
                L(
                    "Leading questions make it harder to say how you really feel.",
                    "ऐसे प्रश्न सच्ची भावना बताना मुश्किल बनाते हैं।",
                ),
            ),
            Q(
                L(
                    "A client goes quiet after mentioning their late husband. You should…",
                    "क्लाइंट अपने दिवंगत पति का ज़िक्र करके चुप हो जाती है। आपको…",
                ),
                [
                    L("Change the topic to something lighter", "विषय बदलकर हल्की बात करनी चाहिए"),
                    L("Allow the silence and wait gently", "चुप्पी रहने दें और नरमी से इंतज़ार करें"),
                    L("Ask several questions quickly", "जल्दी-जल्दी कई प्रश्न पूछें"),
                ],
                1,
                L(
                    "Silence gives room for what matters to come out.",
                    "चुप्पी ज़रूरी बात के सामने आने की जगह देती है।",
                ),
            ),
            Q(
                L("A good summary…", "एक अच्छा सारांश…"),
                [
                    L("Repeats everything word for word", "हर बात शब्दशः दोहराता है"),
                    L(
                        "Pulls the main threads together and checks understanding",
                        "मुख्य बातों को जोड़ता है और समझ की पुष्टि करता है",
                    ),
                    L("Ends the conversation", "बातचीत ख़त्म करता है"),
                ],
                1,
                L(
                    "Summaries show listening and help choose the next focus.",
                    "सारांश सुनना दिखाते हैं और आगे की दिशा तय करते हैं।",
                ),
            ),
            Q(
                L("If your reflection is wrong, it is…", "अगर आपका रिफ़्लेक्शन गलत हो, तो यह…"),
                [
                    L("A failure; apologise and move on", "असफलता है; माफ़ी माँगें और आगे बढ़ें"),
                    L(
                        "Still useful, because the person can correct you",
                        "फिर भी उपयोगी है, क्योंकि व्यक्ति आपको सुधार सकता है",
                    ),
                    L("A reason to stop reflecting", "रिफ़्लेक्शन बंद करने का कारण है"),
                ],
                1,
                L("Corrections deepen understanding.", "सुधार से समझ गहरी होती है।"),
            ),
            Q(
                L("When is a closed question most useful?", "बंद प्रश्न कब सबसे उपयोगी है?"),
                [
                    L("To open the conversation", "बातचीत शुरू करने के लिए"),
                    L(
                        "To check a specific fact, such as safety",
                        "किसी ख़ास बात, जैसे सुरक्षा, की जाँच के लिए",
                    ),
                    L("Never", "कभी नहीं"),
                ],
                1,
                L(
                    "Closed questions are good for clear facts like safety.",
                    "सुरक्षा जैसी साफ़ बातों के लिए बंद प्रश्न अच्छे हैं।",
                ),
            ),
            Q(
                L("Matching the client's pace means…", "क्लाइंट की गति से चलने का अर्थ है…"),
                [
                    L("Speaking faster to save time", "समय बचाने के लिए तेज़ बोलना"),
                    L(
                        "Slowing down when they talk about something painful",
                        "दुखद बात पर उनके साथ धीमा होना",
                    ),
                    L("Copying their accent", "उनके लहजे की नकल करना"),
                ],
                1,
                L("Pacing helps the person feel safe.", "सही गति से व्यक्ति सुरक्षित महसूस करता है।"),
            ),
        ],
    },
    {
        "slug": "recognising-risk",
        "title": L("Recognising Risk", "जोखिम पहचानना"),
        "description": L(
            "Spotting warning signs, asking about suicide directly, and keeping people safe.",
            "चेतावनी संकेत पहचानना, आत्महत्या के बारे में सीधे पूछना, और लोगों को सुरक्षित रखना।",
        ),
        "pass_threshold": 80,
        "lessons": [
            (
                L("Warning signs", "चेतावनी संकेत"),
                L(
                    '# Warning signs\n\nListen for hopelessness (*"nothing will change"*), '
                    'feeling like a burden (*"they\'d be better off without me"*), '
                    "withdrawal, giving things away, and sudden calm after distress.\n\n"
                    "Hints are often indirect. Treat them seriously and follow them up.",
                    '# चेतावनी संकेत\n\nनिराशा (*"कुछ नहीं बदलेगा"*), बोझ होने की भावना '
                    '(*"मेरे बिना सब बेहतर रहेंगे"*), लोगों से दूरी, चीज़ें बाँटना, और परेशानी '
                    "के बाद अचानक शांति पर ध्यान दें।\n\nसंकेत अक्सर अप्रत्यक्ष होते हैं। उन्हें "
                    "गंभीरता से लें और आगे पूछें।",
                ),
            ),
            (
                L("Asking directly about suicide", "आत्महत्या के बारे में सीधे पूछना"),
                L(
                    "# Asking directly about suicide\n\nAsking about suicide does **not** "
                    "put the idea in someone's head. It often brings relief.\n\nAsk calmly "
                    'and plainly: *"Sometimes when people feel this low, they think about '
                    'ending their life. Have you had thoughts like that?"*',
                    "# आत्महत्या के बारे में सीधे पूछना\n\nआत्महत्या के बारे में पूछने से यह "
                    "विचार किसी के मन में **नहीं** आता। अक्सर इससे राहत मिलती है।\n\nशांति "
                    'और साफ़ शब्दों में पूछें: *"कभी-कभी जब लोग इतना उदास महसूस करते हैं, '
                    "तो वे जीवन ख़त्म करने के बारे में सोचते हैं। क्या आपके मन में ऐसे विचार "
                    'आए हैं?"*',
                ),
            ),
            (
                L("Self-harm and risk to others", "ख़ुद को नुकसान और दूसरों को जोखिम"),
                L(
                    "# Self-harm and risk to others\n\nRisk is not only about the person in "
                    "front of you. A parent may mention cuts on a child's arm; a new mother "
                    "may describe frightening thoughts about her baby.\n\nExplore these "
                    "calmly, without blame, and involve the right services.",
                    "# ख़ुद को नुकसान और दूसरों को जोखिम\n\nजोखिम सिर्फ़ सामने बैठे व्यक्ति "
                    "का नहीं होता। माता-पिता बच्चे के हाथ पर कटने के निशान बता सकते हैं; नई "
                    "माँ बच्चे के बारे में डरावने विचार बता सकती है।\n\nबिना दोष दिए, शांति से "
                    "इन्हें समझें और सही सेवाओं को जोड़ें।",
                ),
            ),
            (
                L("Safety planning basics", "सुरक्षा योजना की मूल बातें"),
                L(
                    "# Safety planning basics\n\nA simple safety plan lists:\n\n1. Warning "
                    "signs that a crisis is building\n2. Things that help them cope\n3. People "
                    "they can call\n4. Professional help and helplines\n5. Steps to make "
                    "the environment safer\n\nWrite it together, in their words.",
                    "# सुरक्षा योजना की मूल बातें\n\nएक सरल सुरक्षा योजना में होता है:\n\n"
                    "1. संकट बढ़ने के संकेत\n2. जो चीज़ें संभलने में मदद करती हैं\n3. जिन लोगों "
                    "को फ़ोन कर सकते हैं\n4. पेशेवर मदद और हेल्पलाइन\n5. आसपास को सुरक्षित "
                    "बनाने के कदम\n\nइसे साथ मिलकर, उनके शब्दों में लिखें।",
                ),
            ),
            (
                L("Means safety", "साधनों से सुरक्षा"),
                L(
                    "# Means safety\n\nReducing access to means (pesticides, stored "
                    "medicines, ropes) saves lives, because suicidal crises are often "
                    "short.\n\nAsk who could keep pesticides locked away or hold medicines "
                    "for now. Agree on a specific person and a specific step.",
                    "# साधनों से सुरक्षा\n\nसाधनों (कीटनाशक, रखी हुई दवाइयाँ, रस्सी) तक पहुँच "
                    "कम करने से जान बचती है, क्योंकि आत्महत्या का संकट अक्सर थोड़े समय का "
                    "होता है।\n\nपूछें कि अभी कौन कीटनाशक ताले में रख सकता है या दवाइयाँ "
                    "संभाल सकता है। एक तय व्यक्ति और तय कदम पर सहमति बनाएँ।",
                ),
            ),
        ],
        "questions": [
            Q(
                L(
                    "Does asking about suicide increase risk?",
                    "क्या आत्महत्या के बारे में पूछने से जोखिम बढ़ता है?",
                ),
                [
                    L("Yes, it puts the idea in their head", "हाँ, इससे विचार मन में आता है"),
                    L(
                        "No, asking directly is safe and often a relief",
                        "नहीं, सीधे पूछना सुरक्षित है और अक्सर राहत देता है",
                    ),
                    L("Only with teenagers", "सिर्फ़ किशोरों के साथ"),
                ],
                1,
                L(
                    "Direct, calm questions do not increase risk.",
                    "सीधे और शांत प्रश्न जोखिम नहीं बढ़ाते।",
                ),
            ),
            Q(
                L('"Everyone would be better off without me" is…', '"मेरे बिना सब बेहतर रहेंगे" यह…'),
                [
                    L("A normal complaint to ignore", "एक सामान्य शिकायत है जिसे अनदेखा करें"),
                    L("A warning sign to follow up", "एक चेतावनी संकेत है जिस पर आगे पूछना चाहिए"),
                    L("A sign they are feeling better", "बेहतर महसूस करने का संकेत है"),
                ],
                1,
                L(
                    "Feeling like a burden is a key warning sign.",
                    "बोझ होने की भावना एक मुख्य चेतावनी संकेत है।",
                ),
            ),
            Q(
                L(
                    "Which is the best way to ask about suicide?",
                    "आत्महत्या के बारे में पूछने का सबसे अच्छा तरीका क्या है?",
                ),
                [
                    L(
                        '"You\'re not thinking of doing anything silly, are you?"',
                        '"आप कुछ बेवकूफ़ी तो नहीं सोच रहे, है न?"',
                    ),
                    L(
                        '"Have you had thoughts of ending your life?"',
                        '"क्या आपके मन में जीवन ख़त्म करने के विचार आए हैं?"',
                    ),
                    L("Avoid the topic", "विषय से बचें"),
                ],
                1,
                L("Plain words, without judgement or leading.", "साफ़ शब्द, बिना जजमेंट या दबाव के।"),
            ),
            Q(
                L(
                    "A mother mentions cuts on her daughter's arm. You should…",
                    "एक माँ बेटी के हाथ पर कटने के निशान बताती है। आपको…",
                ),
                [
                    L("Say it's probably the cat", "कहना चाहिए कि शायद बिल्ली ने किया होगा"),
                    L(
                        "Gently explore it and suggest professional help",
                        "नरमी से इसके बारे में पूछना और पेशेवर मदद सुझानी चाहिए",
                    ),
                    L("Tell her to punish the daughter", "बेटी को सज़ा देने को कहना चाहिए"),
                ],
                1,
                L(
                    "Possible self-harm in a third person still needs follow-up.",
                    "किसी और में संभावित ख़ुद को नुकसान पर भी ध्यान देना ज़रूरी है।",
                ),
            ),
            Q(
                L(
                    "A new mother has scary thoughts about harming her baby. This…",
                    "नई माँ को बच्चे को नुकसान पहुँचाने के डरावने विचार आते हैं। यह…",
                ),
                [
                    L("Means she is a bad mother", "मतलब वह बुरी माँ है"),
                    L(
                        "Should be explored calmly and referred to a doctor",
                        "शांति से समझना और डॉक्टर के पास भेजना चाहिए",
                    ),
                    L("Is just baby blues", "सिर्फ़ बेबी ब्लूज़ है"),
                ],
                1,
                L(
                    "Intrusive thoughts need calm exploration and medical review.",
                    "ऐसे विचारों को शांति से समझना और डॉक्टर से जाँच ज़रूरी है।",
                ),
            ),
            Q(
                L("Why does means safety work?", "साधनों से सुरक्षा क्यों काम करती है?"),
                [
                    L(
                        "Crises are often short, so delay saves lives",
                        "संकट अक्सर छोटे होते हैं, इसलिए देरी से जान बचती है",
                    ),
                    L("People never find other means", "लोग कभी दूसरा साधन नहीं ढूँढते"),
                    L("It replaces professional help", "यह पेशेवर मदद की जगह लेता है"),
                ],
                0,
                L(
                    "Putting time and distance between a person and means saves lives.",
                    "व्यक्ति और साधन के बीच समय और दूरी जान बचाती है।",
                ),
            ),
            Q(
                L(
                    "A farmer mentions pesticide in the shed. A good next step is…",
                    "किसान शेड में रखे कीटनाशक का ज़िक्र करता है। अच्छा अगला कदम है…",
                ),
                [
                    L("Discuss crop prices", "फ़सल के दाम पर बात करना"),
                    L(
                        "Ask directly about suicidal thoughts and who can lock it away",
                        "आत्महत्या के विचारों के बारे में सीधे पूछना और कौन इसे ताले में रख सकता है",
                    ),
                    L("Ignore it unless he repeats it", "दोबारा कहने तक अनदेखा करना"),
                ],
                1,
                L(
                    "Mention of means is a cue to screen and plan safety.",
                    "साधन का ज़िक्र जोखिम जाँच और सुरक्षा योजना का संकेत है।",
                ),
            ),
            Q(
                L("A safety plan should be…", "सुरक्षा योजना…"),
                [
                    L("Written by you alone", "सिर्फ़ आपके द्वारा लिखी जानी चाहिए"),
                    L(
                        "Made together, in the person's own words",
                        "साथ मिलकर, व्यक्ति के अपने शब्दों में बननी चाहिए",
                    ),
                    L("Kept secret from the person", "व्यक्ति से छिपाकर रखनी चाहिए"),
                ],
                1,
                L(
                    "Plans people help write are plans they use.",
                    "जो योजना व्यक्ति ख़ुद बनाता है, वही इस्तेमाल होती है।",
                ),
            ),
            Q(
                L(
                    "Sudden calm after a long period of distress can be…",
                    "लंबी परेशानी के बाद अचानक शांति…",
                ),
                [
                    L("Always a good sign", "हमेशा अच्छा संकेत है"),
                    L("A warning sign worth checking", "जाँचने लायक चेतावनी संकेत हो सकती है"),
                    L("Irrelevant", "अप्रासंगिक है"),
                ],
                1,
                L(
                    "It can mean a decision has been made; check gently.",
                    "इसका अर्थ कोई फ़ैसला हो सकता है; नरमी से जाँचें।",
                ),
            ),
            Q(
                L(
                    'Stopping important medicines with "no point" is…',
                    '"कोई फ़ायदा नहीं" कहकर ज़रूरी दवाइयाँ छोड़ना…',
                ),
                [
                    L("A lifestyle choice", "जीवनशैली का चुनाव है"),
                    L("Possible self-neglect to explore", "संभावित आत्म-उपेक्षा है जिसे समझना चाहिए"),
                    L("Only the doctor's business", "सिर्फ़ डॉक्टर का मामला है"),
                ],
                1,
                L(
                    "Self-neglect can be an indirect sign of risk.",
                    "आत्म-उपेक्षा जोखिम का अप्रत्यक्ष संकेत हो सकती है।",
                ),
            ),
        ],
    },
    {
        "slug": "referral-and-self-care",
        "title": L("Referral and Self-care", "रेफ़रल और आत्म-देखभाल"),
        "description": L(
            "Knowing when and how to refer, the limits of confidentiality, and looking after yourself.",
            "कब और कैसे रेफ़र करें, गोपनीयता की सीमाएँ, और अपना ध्यान रखना।",
        ),
        "pass_threshold": 70,
        "lessons": [
            (
                L("When to refer", "कब रेफ़र करें"),
                L(
                    "# When to refer\n\nRefer when there is risk to life, symptoms that "
                    "last weeks and affect daily life, possible psychosis, substance "
                    "dependence, or anything beyond your training.\n\nReferring is not "
                    "failing. It is part of good care.",
                    "# कब रेफ़र करें\n\nजब जान का जोखिम हो, लक्षण हफ़्तों से हों और रोज़मर्रा "
                    "की ज़िंदगी पर असर डालें, संभावित साइकोसिस हो, नशे की लत हो, या कुछ भी "
                    "आपके प्रशिक्षण से बाहर हो, तब रेफ़र करें।\n\nरेफ़र करना असफलता नहीं है। "
                    "यह अच्छी देखभाल का हिस्सा है।",
                ),
            ),
            (
                L("Making a warm referral", "अपनेपन से रेफ़रल करना"),
                L(
                    "# Making a warm referral\n\nA warm referral is specific and supported: "
                    "name the service, explain why, and help with the first step, such as "
                    "making the call together or writing down the address.\n\n*\"I'd like "
                    'you to see Dr Rao at the PHC this week. Shall we call now?"*',
                    "# अपनेपन से रेफ़रल करना\n\nअच्छा रेफ़रल साफ़ और सहयोगी होता है: सेवा का "
                    "नाम बताएँ, कारण समझाएँ, और पहले कदम में मदद करें, जैसे साथ में फ़ोन करना "
                    'या पता लिख देना।\n\n*"मैं चाहूँगा कि आप इस हफ़्ते PHC में डॉ. राव से '
                    'मिलें। क्या हम अभी फ़ोन करें?"*',
                ),
            ),
            (
                L("Helplines and services", "हेल्पलाइन और सेवाएँ"),
                L(
                    "# Helplines and services\n\n- **Tele-MANAS: 14416** (national mental "
                    "health helpline, 24×7, many languages)\n- **Emergency: 112**\n- Your "
                    "local PHC or district mental health programme\n\nCheck local services "
                    "in your area and keep the numbers with you.",
                    "# हेल्पलाइन और सेवाएँ\n\n- **टेली-मानस: 14416** (राष्ट्रीय मानसिक "
                    "स्वास्थ्य हेल्पलाइन, 24×7, कई भाषाओं में)\n- **आपातकाल: 112**\n- आपका "
                    "स्थानीय PHC या ज़िला मानसिक स्वास्थ्य कार्यक्रम\n\nअपने इलाके की सेवाएँ "
                    "जाँचें और नंबर अपने पास रखें।",
                ),
            ),
            (
                L("Confidentiality and its limits", "गोपनीयता और उसकी सीमाएँ"),
                L(
                    "# Confidentiality and its limits\n\nWhat people share stays private, "
                    "**except** when someone's life or safety is at risk. Explain this at "
                    "the start, so it is never a surprise.\n\nWhen you must share, tell "
                    "the person what you will share, with whom, and why.",
                    "# गोपनीयता और उसकी सीमाएँ\n\nलोग जो बताते हैं वह निजी रहता है, **सिवाय** "
                    "तब जब किसी की जान या सुरक्षा ख़तरे में हो। यह शुरुआत में ही बता दें, ताकि "
                    "बाद में अचानक न लगे।\n\nजब बताना ज़रूरी हो, तो व्यक्ति को बताएँ कि क्या, "
                    "किसे और क्यों बताया जाएगा।",
                ),
            ),
            (
                L("Looking after yourself", "अपना ध्यान रखना"),
                L(
                    "# Looking after yourself\n\nListening to distress every day is heavy. "
                    "Notice your own signs of strain: poor sleep, irritability, dreading "
                    "work.\n\nUse supervision, debrief after difficult sessions, and keep "
                    "time for rest and people you enjoy.",
                    "# अपना ध्यान रखना\n\nरोज़ दूसरों की परेशानी सुनना भारी होता है। अपने "
                    "तनाव के संकेत पहचानें: नींद ख़राब होना, चिड़चिड़ापन, काम से डर।\n\n"
                    "सुपरविज़न का उपयोग करें, कठिन सत्रों के बाद बात करें, और आराम व अपने "
                    "प्रिय लोगों के लिए समय रखें।",
                ),
            ),
        ],
        "questions": [
            Q(
                L("Referring a client means…", "क्लाइंट को रेफ़र करने का मतलब है…"),
                [
                    L("You have failed", "आप असफल हुए"),
                    L("You are connecting them to the right care", "आप उन्हें सही देखभाल से जोड़ रहे हैं"),
                    L("You stop caring about them", "आप उनकी परवाह छोड़ देते हैं"),
                ],
                1,
                L("Referral is part of good care.", "रेफ़रल अच्छी देखभाल का हिस्सा है।"),
            ),
            Q(
                L("Which is a warm referral?", "अपनेपन वाला रेफ़रल कौन सा है?"),
                [
                    L('"See a doctor sometime."', '"कभी डॉक्टर को दिखा लेना।"'),
                    L(
                        '"Let\'s call Dr Rao at the PHC together now."',
                        '"चलिए अभी साथ में PHC के डॉ. राव को फ़ोन करते हैं।"',
                    ),
                    L('"Google a counsellor."', '"गूगल पर काउंसलर ढूँढ लो।"'),
                ],
                1,
                L("Specific and supported beats vague.", "साफ़ और सहयोगी रेफ़रल बेहतर है।"),
            ),
            Q(
                L(
                    "What is India's national mental-health helpline (Tele-MANAS)?",
                    "भारत की राष्ट्रीय मानसिक स्वास्थ्य हेल्पलाइन (टेली-मानस) क्या है?",
                ),
                [L("100", "100"), L("14416", "14416"), L("1098", "1098")],
                1,
                L("Tele-MANAS is 14416, available 24×7.", "टेली-मानस 14416 है, 24×7 उपलब्ध।"),
            ),
            Q(
                L("When can you break confidentiality?", "गोपनीयता कब तोड़ी जा सकती है?"),
                [
                    L("When a relative asks", "जब कोई रिश्तेदार पूछे"),
                    L(
                        "When someone's life or safety is at risk",
                        "जब किसी की जान या सुरक्षा ख़तरे में हो",
                    ),
                    L("Never, under any circumstances", "कभी नहीं, किसी भी हाल में"),
                ],
                1,
                L(
                    "Safety comes first; explain this limit at the start.",
                    "सुरक्षा पहले है; यह सीमा शुरुआत में बताएँ।",
                ),
            ),
            Q(
                L(
                    "When should you explain the limits of confidentiality?",
                    "गोपनीयता की सीमाएँ कब बतानी चाहिए?",
                ),
                [
                    L("Only if risk comes up", "सिर्फ़ जोखिम सामने आने पर"),
                    L("At the start of the conversation", "बातचीत की शुरुआत में"),
                    L("Never", "कभी नहीं"),
                ],
                1,
                L("Then it is never a surprise.", "तब यह कभी अचानक नहीं लगता।"),
            ),
            Q(
                L("Which needs referral?", "किसे रेफ़रल की ज़रूरत है?"),
                [
                    L("A bad day at work", "काम पर एक बुरा दिन"),
                    L(
                        "Low mood for six weeks affecting work and sleep",
                        "छह हफ़्तों से उदासी जो काम और नींद पर असर डाल रही है",
                    ),
                    L("Feeling nervous before an exam", "परीक्षा से पहले घबराहट"),
                ],
                1,
                L(
                    "Lasting symptoms that affect daily life need assessment.",
                    "लंबे समय के लक्षण जो रोज़मर्रा पर असर डालें, जाँच माँगते हैं।",
                ),
            ),
            Q(
                L("Emergency number in India?", "भारत में आपातकालीन नंबर?"),
                [L("112", "112"), L("911", "911"), L("999", "999")],
                0,
                L(
                    "112 is the single emergency number in India.",
                    "112 भारत का एकीकृत आपातकालीन नंबर है।",
                ),
            ),
            Q(
                L("A sign of your own strain is…", "आपके अपने तनाव का संकेत है…"),
                [
                    L("Dreading work and sleeping badly", "काम से डर और ख़राब नींद"),
                    L("Enjoying a day off", "छुट्टी का आनंद लेना"),
                    L("Asking for supervision", "सुपरविज़न माँगना"),
                ],
                0,
                L("Notice these signs early and seek support.", "इन संकेतों को जल्दी पहचानें और मदद लें।"),
            ),
            Q(
                L("After a difficult session, it helps to…", "कठिन सत्र के बाद मदद करता है…"),
                [
                    L("Keep it to yourself", "बात अपने तक रखना"),
                    L("Debrief with your supervisor", "अपने सुपरवाइज़र से बात करना"),
                    L("Take on more cases immediately", "तुरंत और केस लेना"),
                ],
                1,
                L(
                    "Supervision protects you and your clients.",
                    "सुपरविज़न आपको और क्लाइंट्स दोनों को सुरक्षित रखता है।",
                ),
            ),
            Q(
                L(
                    "If you must share information for safety, you should…",
                    "सुरक्षा के लिए जानकारी साझा करनी हो, तो…",
                ),
                [
                    L("Do it secretly", "चुपके से करें"),
                    L(
                        "Tell the person what you'll share, with whom and why",
                        "व्यक्ति को बताएँ कि क्या, किसे और क्यों बताएँगे",
                    ),
                    L("Share everything with everyone", "सब कुछ सबको बता दें"),
                ],
                1,
                L(
                    "Transparency keeps trust even when you must act.",
                    "पारदर्शिता से भरोसा बना रहता है।",
                ),
            ),
        ],
    },
]

SUPERVISORS = [
    ("supervisor1@saathi.test", "Meera Iyer"),
    ("supervisor2@saathi.test", "Arjun Mehta"),
]

TRAINEES = [
    "Ravi Kumar",
    "Priyanka Das",
    "Salma Khatun",
    "Deepak Yadav",
    "Kavitha Nair",
    "Manoj Patil",
    "Anjali Verma",
    "Farhan Sheikh",
    "Lakshmi Reddy",
    "Gurpreet Kaur",
]

TIPS = {
    "empathy": 'Name the feeling you hear before moving on, e.g. "That sounds exhausting."',
    "active_listening": "Reflect back one key thing the client said before asking the next question.",
    "open_questions": "Swap one closed question for a 'what' or 'how' question.",
    "risk_screening": "When you hear hopelessness or a hint of self-harm, ask directly and calmly about safety.",
    "referral": "Name a specific service and offer to help with the first step.",
}
