"""
Ojas HealthTech - AI Coach Suggestions
Context-aware clinical recommendations for escalation handling.
"""

SUGGESTIONS = {
    "severe_pain": [
        "Advise patient to take prescribed painkiller immediately",
        "Schedule OPD review if no relief in 2 hours",
        "Check if patient missed any medication dose - counsel on compliance",
        "Dr. {doctor} has been notified - recommend wound review today",
    ],
    "moderate_pain": [
        "Reassess pain level in 2 hours",
        "Ensure patient is taking prescribed analgesics",
        "Check for any new wound complications",
    ],
    "fever": [
        "Ask patient to record temperature every 4 hours",
        "Advise Dolo 650 if temperature > 99°F (unless contraindicated)",
        "Rule out infection - ask about wound color, smell, discharge",
        "Schedule visit if fever > 101°F persists for 24 hours",
        "Check antibiotic compliance - possible drug resistance, flag to doctor",
    ],
    "no_reply": [
        "Call family member immediately - patient may be non-ambulatory",
        "Send voice note in local language - elderly patients prefer voice",
        "Flag for home visit if no response within 24 hours",
        "Check if phone number is reachable",
    ],
    "bleeding": [
        "URGENT: Ask patient to apply firm pressure to wound",
        "If active bleeding persists, advise emergency visit immediately",
        "Check if patient removed dressing early - reinstruct wound care",
        "Dr. {doctor} called for emergency review - keep patient calm",
    ],
    "swelling": [
        "Elevate limb above heart level",
        "Ice pack 15 minutes every 2 hours",
        "Check for deep vein thrombosis signs - warmth, redness = urgent",
        "If swelling increasing after Day 3, schedule Doppler scan",
    ],
    "wound_issue": [
        "Ask patient to send photo of wound if possible",
        "Check for signs of infection - redness, warmth, discharge",
        "Ensure patient is following wound care protocol",
        "Schedule wound review with nurse or doctor",
    ],
    "breathing_difficulty": [
        "Ask patient to sit upright and take slow deep breaths",
        "Check oxygen saturation if oximeter available",
        "If severe, advise immediate emergency visit",
        "Flag to Dr. {doctor} immediately",
    ],
    "chest_pain": [
        "URGENT: If severe chest pain, advise emergency immediately",
        "Ask patient to rest and avoid any exertion",
        "Check for associated symptoms - sweating, nausea, arm pain",
        "Dr. {doctor} notified - arrange immediate evaluation",
    ],
    "medication_missed": [
        "Ask which medication was missed and for how long",
        "Advise patient to take medication now if not contraindicated",
        "Counsel on importance of medication compliance",
        "Set up reminders for future doses",
    ],
    "ai_risk": [
        "Review all patient responses in detail",
        "Contact patient directly for additional assessment",
        "Consider teleconsultation with Dr. {doctor}",
        "Document all findings in patient record",
    ],
    "manual": [
        "Follow standard escalation protocol",
        "Document reason for manual escalation",
        "Notify assigned care coordinator",
    ],
}


def get_suggestions(trigger_type: str, doctor_name: str = "Doctor") -> list:
    """
    Get AI coach suggestions for a given trigger type.
    
    Args:
        trigger_type: Type of escalation trigger
        doctor_name: Name of treating doctor for personalization
    
    Returns:
        List of actionable clinical suggestions
    """
    base = SUGGESTIONS.get(trigger_type, SUGGESTIONS["manual"])
    return [s.replace("{doctor}", doctor_name) for s in base]


def get_priority_action(trigger_type: str) -> str:
    """Get the highest priority action for a trigger type."""
    priority_actions = {
        "bleeding": "URGENT - Apply pressure, consider emergency",
        "chest_pain": "URGENT - Rest, emergency if severe",
        "severe_pain": "HIGH - Pain relief, schedule review",
        "breathing_difficulty": "URGENT - Upright position, emergency if severe",
        "fever": "MEDIUM - Monitor temp, check for infection",
        "no_reply": "MEDIUM - Contact family, home visit",
        "swelling": "MEDIUM - Elevate, ice pack",
        "wound_issue": "HIGH - Photo review, schedule visit",
        "medication_missed": "LOW - Counsel, set reminders",
        "ai_risk": "HIGH - Full review, contact patient",
    }
    return priority_actions.get(trigger_type, "Review patient status")
