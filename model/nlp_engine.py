"""
NLP Engine - Keyword extraction and classification from user symptoms.
Uses rule-based NLP with scikit-learn TF-IDF vectorizer for keyword scoring.
"""

import re
from sklearn.feature_extraction.text import TfidfVectorizer

# ──────────────────────────────────────────────
# Symptom / Condition Keyword Dictionaries
# ──────────────────────────────────────────────

INJURY_KEYWORDS = [
    "knee pain", "knee", "back pain", "back", "shoulder pain", "shoulder",
    "ankle", "ankle pain", "hip pain", "hip", "wrist pain", "wrist",
    "neck pain", "neck", "injury", "pain", "sprain", "strain", "fracture",
    "arthritis", "inflammation", "swelling", "stiffness",
]

FATIGUE_KEYWORDS = [
    "fatigue", "tired", "exhausted", "low energy", "weakness", "weak",
    "sluggish", "lethargic", "burnout", "burn out", "no energy", "sleepy",
    "sleep deprived", "insomnia", "poor sleep",
]

CARDIO_ISSUE_KEYWORDS = [
    "breathless", "shortness of breath", "chest pain", "palpitation",
    "heart", "hypertension", "high blood pressure", "dizzy", "dizziness",
]

STRESS_KEYWORDS = [
    "stress", "anxiety", "anxious", "depressed", "depression",
    "overwhelmed", "mental health", "panic",
]

DIET_ISSUE_KEYWORDS = [
    "diabetes", "diabetic", "thyroid", "pcod", "pcos",
    "cholesterol", "obesity", "obese", "underweight",
]

# Fitness level tiers for classification
BEGINNER_SIGNALS    = ["no exercise", "sedentary", "never worked out", "beginner", "just starting"]
ADVANCED_SIGNALS    = ["athlete", "gym", "years of training", "advanced", "competitive", "marathon"]


def _normalize(text: str) -> str:
    """Lowercase and strip extra whitespace from input."""
    return re.sub(r"\s+", " ", text.lower().strip())


def extract_risk_factors(symptoms: str) -> dict:
    """
    Parse free-text symptoms and return a structured risk-factor dict.

    Returns:
        {
          "injury_zones": list of detected injury areas,
          "fatigue": bool,
          "cardio_risk": bool,
          "stress": bool,
          "diet_conditions": list,
          "raw_keywords": list of all matched keywords,
        }
    """
    text = _normalize(symptoms)
    result = {
        "injury_zones": [],
        "fatigue": False,
        "cardio_risk": False,
        "stress": False,
        "diet_conditions": [],
        "raw_keywords": [],
    }

    # Injury detection
    for kw in INJURY_KEYWORDS:
        if kw in text:
            if kw not in result["raw_keywords"]:
                result["raw_keywords"].append(kw)
            # Map generic 'pain' only if no specific zone found yet
            zone = kw.replace(" pain", "").strip()
            if zone and zone not in result["injury_zones"]:
                result["injury_zones"].append(zone)

    # Fatigue
    for kw in FATIGUE_KEYWORDS:
        if kw in text:
            result["fatigue"] = True
            if kw not in result["raw_keywords"]:
                result["raw_keywords"].append(kw)

    # Cardio risk
    for kw in CARDIO_ISSUE_KEYWORDS:
        if kw in text:
            result["cardio_risk"] = True
            if kw not in result["raw_keywords"]:
                result["raw_keywords"].append(kw)

    # Stress / mental health
    for kw in STRESS_KEYWORDS:
        if kw in text:
            result["stress"] = True
            if kw not in result["raw_keywords"]:
                result["raw_keywords"].append(kw)

    # Diet-related conditions
    for kw in DIET_ISSUE_KEYWORDS:
        if kw in text:
            if kw not in result["diet_conditions"]:
                result["diet_conditions"].append(kw)
            if kw not in result["raw_keywords"]:
                result["raw_keywords"].append(kw)

    return result


def classify_fitness_level(age: int, lifestyle: str, symptoms: str) -> str:
    """
    Classify user into beginner / intermediate / advanced based on lifestyle
    and any explicit signals in their symptom text.

    Returns: "beginner" | "intermediate" | "advanced"
    """
    text = _normalize(symptoms)

    for sig in ADVANCED_SIGNALS:
        if sig in text:
            return "advanced"

    for sig in BEGINNER_SIGNALS:
        if sig in text:
            return "beginner"

    # Lifestyle-based default
    mapping = {
        "sedentary":  "beginner",
        "moderate":   "intermediate",
        "active":     "advanced",
    }
    level = mapping.get(lifestyle.lower(), "beginner")

    # Age-based adjustments
    if age > 60 and level == "advanced":
        level = "intermediate"
    if age > 70:
        level = "beginner"

    return level


def get_bmi_category(weight_kg: float, height_cm: float) -> str:
    """Return BMI category string."""
    height_m = height_cm / 100
    bmi = weight_kg / (height_m ** 2)
    if bmi < 18.5:
        return "underweight"
    elif bmi < 25:
        return "normal"
    elif bmi < 30:
        return "overweight"
    else:
        return "obese"


def get_bmi_value(weight_kg: float, height_cm: float) -> float:
    """Return raw BMI value."""
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 1)
