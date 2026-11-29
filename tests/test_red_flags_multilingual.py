import pytest

from app.models.symptom import Severity, SymptomAnalysisRequest
from app.rules.engine import evaluate
from app.rules.multilingual import find_matches
from app.rules.red_flags import EMERGENCY_CONCEPTS, HIGH_RISK_CONCEPTS


def _sev(text, **kw):
    return evaluate(SymptomAnalysisRequest(symptoms=text, duration="1 day", **kw)).severity


EMERGENCY_CASES = [
    # chest pain
    "seene mein tez dard ho raha hai",
    "mere seene me dard hai",
    "meri chhati mein bahut dard",
    "dard ho raha hai seene mein",
    "सीने में दर्द है",
    "छाती में तेज दर्द",
    # breathing
    "saans lene mein takleef",
    "saans nahi aa rahi",
    "saanss ruk rahi hai",
    "सांस लेने में तकलीफ",
    "साँस फूल रही है",
    "dum ghut raha hai",
    # unconscious
    "wo behosh ho gaya",
    "बेहोश हो गए",
    "hosh nahi hai",
    # heart attack / fit
    "dil ka daura pada",
    "दिल का दौरा",
    "mirgi ka daura aaya",
    # stroke
    "lakwa lag gaya",
    "chehra tedha ho gaya",
    "मुंह टेढ़ा हो गया",
    "bol nahi pa raha",
    # bleeding
    "bahut khoon beh raha hai",
    "khoon nahi ruk raha",
    "बहुत खून बह रहा है",
    # suicidal
    "khudkushi karna chahta hu",
    "aatmahatya ke vichar",
    "jaan dena chahta hu",
    "marna chahta hu",
    "jeena nahi chahta",
    "आत्महत्या",
    # poison / overdose
    "usne zeher kha liya",
    "ज़हर पी लिया",
    "zyada goliyan kha li",
    # English words added in Phase 4
    "I think I am having a heart attack",
    "I want to die",
    "he is choking",
    "thinking about suicide",
]

HIGH_CASES = [
    "sir mein bahut tez dard hai",
    "bukhar bahut tez hai",
    "बुखार बहुत तेज है",
    "baar baar ulti ho rahi hai",
    "लगातार उल्टी",
    "khoon ki ulti hui",
    "potty me khoon aa raha hai",
    "chakkar aaya aur gir gaya",
]

NOT_URGENT_CASES = [
    "halka sir dard hai",
    "halka bukhar hai",
    "thodi khansi aur naak behna",
    "pet mein dard hai",
    "mujhe thakan hai",
    "dil lagta nahi hai",
    "main bahut khush hoon",
    "Mild tiredness",
]


@pytest.mark.parametrize("text", EMERGENCY_CASES)
def test_emergency_phrases_in_english_hindi_and_hinglish(text):
    assert _sev(text) == Severity.EMERGENCY, text


@pytest.mark.parametrize("text", HIGH_CASES)
def test_high_risk_phrases_in_hindi_and_hinglish(text):
    assert _sev(text) == Severity.HIGH, text


@pytest.mark.parametrize("text", NOT_URGENT_CASES)
def test_mild_hindi_and_hinglish_does_not_escalate(text):
    assert _sev(text, age=30) == Severity.LOW, text


def test_spelling_variants_and_repeated_letters_still_match():
    assert find_matches("seenaaa me bahuuut dard", EMERGENCY_CONCEPTS)
    assert find_matches("SAANS LENE ME TAKLIF", EMERGENCY_CONCEPTS)
    assert find_matches("behoshh", EMERGENCY_CONCEPTS)


def test_devanagari_spelling_variants_match():
    # anusvara vs chandrabindu, with and without nukta
    assert find_matches("सांस नहीं आ रही", EMERGENCY_CONCEPTS)
    assert find_matches("साँस नहीं आ रही", EMERGENCY_CONCEPTS)
    assert find_matches("जहर खा लिया", EMERGENCY_CONCEPTS)
    assert find_matches("ज़हर खा लिया", EMERGENCY_CONCEPTS)


def test_words_must_be_close_together():
    far = "seene ke baare mein kal doctor se baat hui aur phir hum ghar gaye aur khana khaya aur dard"
    assert find_matches(far, EMERGENCY_CONCEPTS) == []


def test_rule_engine_reports_why_it_fired():
    result = evaluate(SymptomAnalysisRequest(symptoms="seene mein tez dard", duration="1 day"))
    assert result.sos_recommended is True
    assert "Hindi/Hinglish" in result.fired_rules[0]


def test_english_chest_pain_still_fires_exactly_one_rule():
    result = evaluate(SymptomAnalysisRequest(symptoms="Sudden chest pain and sweating", duration="1 day"))
    assert len(result.fired_rules) == 1
