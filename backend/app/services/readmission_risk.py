"""
Ojas HealthTech - Readmission Risk Prediction
Heuristic-based prediction of 30-day readmission probability.
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


def predict_readmission_risk(patient, missed_count: int, open_escalations: int) -> str:
    """
    Predict readmission risk based on patient data and monitoring metrics.
    
    Args:
        patient: Patient model instance
        missed_count: Number of missed check-ins
        open_escalations: Number of open escalations
    
    Returns:
        Risk level: LOW, MEDIUM, or HIGH
    """
    risk_factors = 0
    
    # Age factor
    if patient.age > 75:
        risk_factors += 2
    elif patient.age > 60:
        risk_factors += 1
    
    # Surgery complexity (simplified)
    complex_surgeries = ["cabg", "transplant", "neurosurgery", "orthopedic", "joint replacement"]
    surgery_lower = patient.surgery_type.lower()
    if any(s in surgery_lower for s in complex_surgeries):
        risk_factors += 2
    
    # Missed check-ins
    if missed_count >= 5:
        risk_factors += 3
    elif missed_count >= 3:
        risk_factors += 2
    elif missed_count >= 1:
        risk_factors += 1
    
    # Open escalations
    if open_escalations >= 2:
        risk_factors += 2
    elif open_escalations >= 1:
        risk_factors += 1
    
    # Current risk level
    if patient.risk_level == "CRITICAL":
        risk_factors += 3
    elif patient.risk_level == "HIGH":
        risk_factors += 2
    elif patient.risk_level == "MEDIUM":
        risk_factors += 1
    
    # Response rate
    if patient.response_rate < 30:
        risk_factors += 2
    elif patient.response_rate < 60:
        risk_factors += 1
    
    # Determine risk
    if risk_factors >= 6:
        return "HIGH"
    elif risk_factors >= 3:
        return "MEDIUM"
    return "LOW"


def get_readmission_recommendations(risk_level: str) -> list:
    """Get clinical recommendations based on readmission risk."""
    recommendations = {
        "LOW": [
            "Continue standard monitoring protocol",
            "Schedule follow-up at Day 14",
            "Provide discharge education materials",
        ],
        "MEDIUM": [
            "Increase monitoring frequency",
            "Schedule follow-up within 7 days",
            "Consider home health visit",
            "Medication reconciliation recommended",
        ],
        "HIGH": [
            "Schedule immediate follow-up (within 48 hours)",
            "Consider readmission for evaluation",
            "Home health evaluation needed",
            "Care coordinator to contact patient/family",
            "Review discharge medications urgently",
        ],
    }
    return recommendations.get(risk_level, recommendations["LOW"])
