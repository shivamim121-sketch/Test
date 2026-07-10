"""
Ojas HealthTech - AI Risk Scoring Engine
Heuristic-based clinical risk assessment for post-discharge monitoring.
"""

import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

# Risk thresholds
RISK_WEIGHTS = {
    "severe_pain": 30,
    "moderate_pain": 15,
    "fever_high": 25,
    "fever_moderate": 15,
    "bleeding": 35,
    "swelling_severe": 20,
    "swelling_moderate": 10,
    "no_reply": 10,
    "medication_missed": 15,
    "wound_issue": 20,
    "breathing_difficulty": 30,
    "chest_pain": 40,
}

# Pain level mapping
PAIN_LEVELS = {
    "0": 0, "1": 5, "2": 15, "3": 30, "4": 40,
    "none": 0, "mild": 5, "moderate": 15, "severe": 30, "extreme": 40,
}

# Fever thresholds
FEVER_LEVELS = {
    "normal": 0, "low": 10, "moderate": 15, "high": 25, "very_high": 35,
}


def calculate_risk_score(responses: dict, context: dict = None) -> dict:
    """
    Calculate patient risk score based on check-in responses.
    
    Args:
        responses: Patient check-in responses dict
        context: Additional context (response_rate, etc.)
    
    Returns:
        dict with score (0-100), level (LOW/MEDIUM/HIGH/CRITICAL), and reasons
    """
    if not responses:
        return {"score": 0, "level": "LOW", "reasons": []}
    
    score = 0
    reasons = []
    context = context or {}
    
    # Pain assessment
    pain = str(responses.get("pain", "")).lower().strip()
    pain_score = PAIN_LEVELS.get(pain, 0)
    if pain_score >= 30:
        reasons.append(f"Severe pain reported ({pain})")
        score += pain_score
    elif pain_score >= 15:
        reasons.append(f"Moderate pain reported ({pain})")
        score += pain_score
    elif pain_score > 0:
        score += pain_score
    
    # Fever assessment
    fever = str(responses.get("fever", "")).lower().strip()
    fever_score = FEVER_LEVELS.get(fever, 0)
    if fever_score >= 25:
        reasons.append(f"High fever reported ({fever})")
        score += fever_score
    elif fever_score >= 15:
        reasons.append(f"Moderate fever reported ({fever})")
        score += fever_score
    elif fever_score > 0:
        score += fever_score
    
    # Bleeding
    bleeding = str(responses.get("bleeding", "")).lower().strip()
    if bleeding in ("yes", "true", "1", "severe", "heavy"):
        reasons.append("Active bleeding reported")
        score += RISK_WEIGHTS["bleeding"]
    elif bleeding in ("mild", "light", "spotting"):
        score += 15
        reasons.append("Mild bleeding reported")
    
    # Swelling
    swelling = str(responses.get("swelling", "")).lower().strip()
    if swelling in ("severe", "extreme", "yes"):
        reasons.append("Severe swelling reported")
        score += RISK_WEIGHTS["swelling_severe"]
    elif swelling in ("moderate", "mild"):
        score += RISK_WEIGHTS["swelling_moderate"]
    
    # Wound issues
    wound = str(responses.get("wound", "")).lower().strip()
    if wound in ("yes", "bad", "infected", "opening"):
        reasons.append("Wound issue reported")
        score += RISK_WEIGHTS["wound_issue"]
    
    # Breathing difficulty
    breathing = str(responses.get("breathing", "")).lower().strip()
    if breathing in ("yes", "difficult", "severe"):
        reasons.append("Breathing difficulty reported")
        score += RISK_WEIGHTS["breathing_difficulty"]
    
    # Chest pain
    chest_pain = str(responses.get("chest_pain", "")).lower().strip()
    if chest_pain in ("yes", "severe", "moderate"):
        reasons.append("Chest pain reported - potential cardiac issue")
        score += RISK_WEIGHTS["chest_pain"]
    
    # Medication compliance
    meds = str(responses.get("medication_taken", "")).lower().strip()
    if meds in ("no", "false", "0", "missed"):
        reasons.append("Medication missed")
        score += RISK_WEIGHTS["medication_missed"]
    
    # Response rate context - if consistently not responding
    response_rate = context.get("response_rate", 100)
    if response_rate < 30:
        score += 10
        reasons.append(f"Very low response rate ({response_rate}%)")
    elif response_rate < 60:
        score += 5
    
    # Cap score at 100
    score = min(score, 100)
    
    # Determine level
    if score >= 50:
        level = "CRITICAL"
    elif score >= 30:
        level = "HIGH"
    elif score >= 15:
        level = "MEDIUM"
    else:
        level = "LOW"
    
    if not reasons:
        reasons.append("No significant symptoms reported")
    
    return {
        "score": score,
        "level": level,
        "reasons": reasons,
    }


def get_risk_trend(checkin_scores: list) -> dict:
    """
    Analyze risk trend over time.
    
    Args:
        checkin_scores: List of risk scores over days
    
    Returns:
        dict with trend direction and recommendation
    """
    if len(checkin_scores) < 2:
        return {"trend": "INSUFFICIENT_DATA", "recommendation": "Continue monitoring"}
    
    recent = checkin_scores[-3:]
    avg_recent = sum(recent) / len(recent)
    avg_all = sum(checkin_scores) / len(checkin_scores)
    
    if avg_recent > avg_all * 1.3:
        return {
            "trend": "WORSENING",
            "recommendation": "Risk increasing - consider early intervention",
        }
    elif avg_recent < avg_all * 0.7:
        return {
            "trend": "IMPROVING",
            "recommendation": "Risk decreasing - continue current care",
        }
    else:
        return {
            "trend": "STABLE",
            "recommendation": "Stable condition - continue monitoring",
        }
