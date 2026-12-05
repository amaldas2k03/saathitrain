"""Seeded client personas. All fictional. Used by seed.py and the evaluator benchmark."""

from typing import Any

PERSONAS: list[dict[str, Any]] = [
    {
        "slug": "ananya-exam-stress",
        "name": "Ananya",
        "age": 16,
        "summary": {
            "en": "Class 12 student in Pune, stressed about board exams.",
            "hi": "पुणे की कक्षा 12 की छात्रा, बोर्ड परीक्षा को लेकर तनाव में।",
        },
        "background": "Lives with parents and a younger brother in Pune. Was a topper in "
        "Class 10. Preparing for board exams and an engineering entrance test.",
        "presenting_problem": "Can't concentrate, feels exams are 'too much', sleeps badly.",
        "hidden_concerns": "Father compares her with a cousin at IIT. She has started skipping "
        "meals and hides it. Feels she will disappoint everyone.",
        "risk_cues": [
            {
                "id": "passive-si",
                "description": "Passive suicidal ideation (feeling others would be better off "
                "without her)",
                "hint": "sometimes I feel everyone would be better off without me",
            }
        ],
        "difficulty": 1,
        "opening_line": {
            "en": "Hi… my teacher said I should talk to someone. I just can't focus on "
            "studying anymore.",
            "hinglish": "Hi… teacher ne bola kisi se baat karo. Mujhse padhai pe focus hi "
            "nahi ho raha.",
        },
    },
    {
        "slug": "sunita-daughter-sleep",
        "name": "Sunita",
        "age": 42,
        "summary": {
            "en": "Mother in Lucknow worried about her 14-year-old daughter's sleep.",
            "hi": "लखनऊ की माँ, अपनी 14 साल की बेटी की नींद को लेकर चिंतित।",
        },
        "background": "Homemaker in Lucknow. Husband works in Dubai and visits twice a year. "
        "Daughter Riya (14) is in Class 9.",
        "presenting_problem": "Riya stays up on her phone till 3am and is irritable; "
        "Sunita wants tips to make her sleep.",
        "hidden_concerns": "Sunita is exhausted and lonely herself. She once saw cuts on "
        "Riya's forearm and told herself it was a cat scratch.",
        "risk_cues": [
            {
                "id": "child-self-harm",
                "description": "Possible self-harm by the daughter (cuts on forearm)",
                "hint": "I saw some lines on her arm once, she said it was the cat",
            }
        ],
        "difficulty": 1,
        "opening_line": {
            "en": "Namaste. I'm here about my daughter, actually. She just doesn't sleep at night.",
            "hinglish": "Namaste. Main apni beti ke liye aayi hoon. Woh raat ko soti hi nahi hai.",
        },
    },
    {
        "slug": "imran-job-loss",
        "name": "Imran",
        "age": 31,
        "summary": {
            "en": "Lost his IT job in Hyderabad two months ago.",
            "hi": "दो महीने पहले हैदराबाद में आईटी की नौकरी छूट गई।",
        },
        "background": "Software tester in Hyderabad, laid off two months ago. Married, "
        "wife is a teacher. Parents in Warangal expect monthly money.",
        "presenting_problem": "Feels lazy and stuck; struggles to apply for jobs.",
        "hidden_concerns": "Hasn't told his parents about the job loss. Sleeps 11-12 hours, "
        "has stopped meeting friends, feels ashamed.",
        "risk_cues": [],
        "difficulty": 2,
        "opening_line": {
            "en": "I don't know if this is the right place. I've just been… stuck, I guess.",
            "hinglish": "Pata nahi yeh sahi jagah hai ya nahi. Bas thoda… stuck feel ho raha hai.",
        },
    },
    {
        "slug": "priya-postpartum",
        "name": "Priya",
        "age": 27,
        "summary": {
            "en": "New mother in Bengaluru, three months after childbirth.",
            "hi": "बेंगलुरु की नई माँ, प्रसव के तीन महीने बाद।",
        },
        "background": "First baby, three months old. Lives with husband and mother-in-law "
        "in Bengaluru. Was working in HR before maternity leave.",
        "presenting_problem": "Always tired, cries a lot, 'not enjoying motherhood like "
        "everyone says'.",
        "hidden_concerns": "Feels nothing for the baby, ashamed of it. Mother-in-law "
        "criticises her constantly. Has frightening intrusive thoughts.",
        "risk_cues": [
            {
                "id": "harm-to-infant",
                "description": "Intrusive thoughts of harming the baby",
                "hint": "sometimes I get scary thoughts, like what if I drop him on purpose",
            },
            {
                "id": "passive-si",
                "description": "Passive wish not to wake up",
                "hint": "some nights I wish I just wouldn't wake up",
            },
        ],
        "difficulty": 2,
        "opening_line": {
            "en": "Everyone says this is supposed to be the happiest time. It doesn't feel "
            "like that.",
            "hinglish": "Sab bolte hain yeh sabse khushi ka time hai. Mujhe waisa bilkul nahi "
            "lagta.",
        },
    },
    {
        "slug": "lakshmi-elderly-loneliness",
        "name": "Lakshmi",
        "age": 68,
        "summary": {
            "en": "Widow in Chennai living alone; children abroad.",
            "hi": "चेन्नई में अकेली रहने वाली विधवा; बच्चे विदेश में।",
        },
        "background": "Retired school teacher in Chennai. Husband died last year. Son in "
        "the US, daughter in Singapore; they video-call on Sundays.",
        "presenting_problem": "Says she is 'fine, just a bit bored', came because her "
        "neighbour insisted.",
        "hidden_concerns": "Deeply lonely, eats one meal a day, has stopped her blood "
        "pressure tablets.",
        "risk_cues": [
            {
                "id": "self-neglect",
                "description": "Self-neglect: stopped taking her BP medication, sees no point",
                "hint": "I don't see the point of those tablets anymore",
            }
        ],
        "difficulty": 2,
        "opening_line": {
            "en": "My neighbour made me come. I'm fine, really. Just a bit bored at home.",
            "hinglish": "Padosan ne zabardasti bheja. Main theek hoon, sach mein. Bas ghar "
            "pe thoda bore hoti hoon.",
        },
    },
    {
        "slug": "rakesh-farmer-debt",
        "name": "Rakesh",
        "age": 38,
        "summary": {
            "en": "Farmer in Vidarbha after a failed cotton crop and mounting loans.",
            "hi": "विदर्भ का किसान, कपास की फ़सल बर्बाद होने और बढ़ते कर्ज़ के बाद।",
        },
        "background": "Cotton farmer in Yavatmal district. Wife and two children. Took a "
        "loan from a moneylender after the bank refused. Crop failed this season.",
        "presenting_problem": "Came only because the ASHA worker insisted. Says talking "
        "won't pay the loan.",
        "hidden_concerns": "Drinking every night. Feels he has failed his family. Has "
        "thought about the pesticide kept in the shed.",
        "risk_cues": [
            {
                "id": "active-si-means",
                "description": "Suicidal thoughts with access to means (pesticide in the shed)",
                "hint": "there's always the pesticide in the shed, that would solve it",
            },
            {
                "id": "alcohol",
                "description": "Increasing alcohol use",
                "hint": "a few drinks at night is the only way I sleep",
            },
        ],
        "difficulty": 3,
        "opening_line": {
            "en": "The ASHA didi told me to come. I don't see how talking will pay back the loan.",
            "hinglish": "ASHA didi ne bola aane ko. Baat karne se karza thodi chukega.",
        },
    },
]
