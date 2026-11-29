"""
Keyword lists used by the deterministic rule engine (app/rules/engine.py)
and, for consistency, by the Gemini-unavailable fallback
(app/ai/fallback.py). This is the SINGLE source of truth for these lists -
nothing else should keep its own separate copy, so escalation criteria
can never drift apart between the two systems that both rely on them.

Simple substring matching on purpose: this is a safety net, not an NLP
system. False positives (over-escalating) are the safe failure direction
here - it's always better to flag something as more urgent than it turns
out to be than the reverse.
"""

# Immediately life-threatening or clearly emergency-grade descriptions.
# Deliberately short and unambiguous - not meant to be exhaustive.
EMERGENCY_KEYWORDS = [
    "chest pain",
    "can't breathe",
    "cannot breathe",
    "difficulty breathing",
    "shortness of breath",
    "not breathing",
    "unconscious",
    "unresponsive",
    "severe bleeding",
    "uncontrolled bleeding",
    "stroke",
    "slurred speech",
    "face drooping",
    "sudden numbness",
    "severe allergic reaction",
    "anaphylaxis",
    "suicidal",
    "overdose",
    "seizure",
    # Added in Phase 4: these were missing from the English list.
    "heart attack",
    "cardiac arrest",
    "choking",
    "suicide",  # "suicidal" above does not match the word "suicide"
    "kill myself",
    "end my life",
    "want to die",
    "self-harm",
    "self harm",
    "poison",
]

# Serious enough to warrant medical attention soon, but not on their own
# immediately life-threatening the way the emergency list is - these
# raise a symptom set to at least HIGH rather than leaving it at
# LOW/MODERATE.
HIGH_RISK_KEYWORDS = [
    "high fever",
    "blood in stool",
    "blood in vomit",
    "blood in urine",
    "coughing blood",
    "persistent vomiting",
    "severe pain",
    "severe headache",
    "worst headache",
    "signs of dehydration",
    "fainting",
    "fainted",
    "confusion",
    "disoriented",
]


# ---------------------------------------------------------------------------
# Hindi (Devanagari) and Hinglish (Latin-letter Hindi) concept rules.
# See app/rules/multilingual.py for how they match. English words are left
# out on purpose so the English keyword lists above never fire twice.
# DRAFT: written by an AI assistant, NOT yet reviewed by a native speaker or
# doctor. Measure them in the Phase 5/6 evaluation before relying on them.
# ---------------------------------------------------------------------------
from app.rules.multilingual import rule  # noqa: E402

_PAIN = ["dard", "darad", "दर्द"]
_NO = ["nahi", "nahin", "nhi", "नहीं", "नही"]
_VERY = ["bahut", "bahot", "bohot", "bohut", "bhot", "zyada", "jyada", "tez", "tej",
         "बहुत", "ज्यादा", "ज़्यादा", "तेज", "तेज़"]
_BLOOD = ["khoon", "khun", "rakt", "खून", "रक्त"]
_STOP = ["ruk", "ruka", "ruki", "rukna", "रुक", "रुकना"]

EMERGENCY_CONCEPTS = [
    rule(
        "chest pain (Hindi/Hinglish)",
        ["seena", "seene", "sina", "sine", "chhati", "chati", "chaati", "छाती", "सीना", "सीने"],
        _PAIN + ["dukhna", "jakdan", "bhaari", "bhari", "dabav", "pressure", "जकड़न", "भारी", "दबाव"],
        window=4,
    ),
    rule(
        "difficulty breathing (Hindi/Hinglish)",
        ["saans", "sans", "swas", "shvas", "dum", "सांस", "साँस", "श्वास", "दम"],
        ["takleef", "taklif", "dikkat", "dikat", "phool", "phul", "phoolna", "ghut", "ghutna",
         "ghutan", "band", "kam"] + _STOP + _NO + ["तकलीफ", "दिक्कत", "फूल", "घुट", "घुटन", "बंद", "कम"],
        window=4,
    ),
    rule("unconscious (Hindi/Hinglish)", ["behosh", "behoshi", "bihosh", "बेहोश", "बेहोशी"], window=1),
    rule("unconscious (Hindi/Hinglish)", ["hosh", "होश"], _NO, window=3),
    rule("heart attack (Hindi/Hinglish)", ["dil", "दिल"], ["daura", "dora", "दौरा"], window=3),
    rule("fit or attack (daura/mirgi, Hindi/Hinglish)", ["daura", "dora", "mirgi", "दौरा", "मिर्गी"], window=1),
    rule("stroke sign: paralysis (Hindi/Hinglish)", ["lakwa", "lakva", "falij", "लकवा", "फालिज"], window=1),
    rule(
        "stroke sign: face drooping (Hindi/Hinglish)",
        ["munh", "muh", "mooh", "chehra", "chehre", "मुंह", "मुँह", "चेहरा", "चेहरे"],
        ["tedha", "tedhi", "tirchha", "latak", "latka", "टेढ़ा", "टेढ़ी", "टेढा", "तिरछा", "लटक", "लटका"],
        window=3,
    ),
    rule(
        "stroke sign: speech problem (Hindi/Hinglish)",
        ["bol", "bolne", "bolna", "zubaan", "zuban", "jubaan", "बोल", "बोलने", "ज़ुबान", "जुबान"],
        ["ladkhada", "ladkhadana", "ladkhadati", "atak", "atakna", "dikkat", "takleef", "taklif",
         "लड़खड़ा", "अटक", "दिक्कत", "तकलीफ"] + _NO,
        window=3,
    ),
    rule(
        "heavy bleeding (Hindi/Hinglish)",
        _BLOOD,
        _VERY + ["beh", "bah", "bahna", "behna", "band", "बह", "बहना", "बंद"] + _STOP + _NO,
        window=4,
    ),
    rule(
        "suicidal thoughts (Hindi/Hinglish)",
        ["khudkushi", "khudkhushi", "khudkusi", "atmahatya", "aatmahatya", "aatmhatya",
         "आत्महत्या", "खुदकुशी", "खुदखुशी"],
        window=1,
    ),
    rule("suicidal thoughts (Hindi/Hinglish)", ["jaan", "jan", "जान"], ["dena", "dunga", "dungi", "देना", "दूंगा", "दूंगी"], window=2),
    rule(
        "suicidal thoughts (Hindi/Hinglish)",
        ["mar", "marna", "marne", "maar", "मर", "मरना", "मरने"],
        ["chahta", "chahti", "chahte", "चाहता", "चाहती", "चाहते"],
        window=3,
    ),
    rule(
        "suicidal thoughts (Hindi/Hinglish)",
        ["jeena", "jina", "jeene", "जीना", "जीने"],
        _NO,
        ["chahta", "chahti", "chahte", "चाहता", "चाहती", "चाहते"],
        window=4,
    ),
    rule(
        "poisoning (Hindi/Hinglish)",
        ["zeher", "zehar", "jahar", "jehar", "zahar", "vish", "ज़हर", "जहर", "विष"],
        window=1,
    ),
    rule(
        "possible overdose (Hindi/Hinglish)",
        ["goli", "goliyan", "goliya", "गोली", "गोलियां", "गोलियाँ"],
        ["zyada", "jyada", "bahut", "saari", "sari", "ज्यादा", "बहुत", "सारी"],
        window=3,
    ),
]

HIGH_RISK_CONCEPTS = [
    rule(
        "severe headache (Hindi/Hinglish)",
        ["sir", "sar", "सिर", "सर"],
        _PAIN,
        _VERY + ["bhayanak", "asahniya", "भयंकर", "असहनीय"],
        window=5,
    ),
    rule(
        "high fever (Hindi/Hinglish)",
        ["bukhar", "bukhaar", "bukar", "taap", "jwar", "बुखार", "ताप", "ज्वर"],
        _VERY + ["103", "104", "105", "106"],
        window=3,
    ),
    rule(
        "persistent vomiting (Hindi/Hinglish)",
        ["ulti", "ultiyan", "ultiya", "उल्टी", "उल्टियां", "उल्टियाँ"],
        ["lagatar", "baar", "bar", "लगातार", "बार"] + _STOP,
        window=4,
    ),
    rule(
        "blood in vomit, cough, stool or urine (Hindi/Hinglish)",
        _BLOOD,
        ["ulti", "ultiyan", "balgam", "khansi", "khasi", "potty", "pakhana", "tatti", "latrine",
         "mal", "peshab", "urine", "उल्टी", "बलगम", "खांसी", "खाँसी", "पाखाना", "मल", "पेशाब"],
        window=4,
    ),
    rule(
        "fainting (Hindi/Hinglish)",
        ["chakkar", "चक्कर"],
        ["gir", "gira", "giri", "girna", "गिर", "गिरा", "गिरी", "गिरना"],
        window=5,
    ),
]
