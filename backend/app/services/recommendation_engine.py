"""Recommendation engine — maps risk drivers to traceable decision-support suggestions."""
from typing import List, Dict, Any

# Configurable rule table: (condition_check, risk_driver, recommendation, priority, role)
_RULES = [
    {
        "condition": lambda p: p.get("approval_delay_days", 0) > 60,
        "risk_driver": "Approval Stagnation",
        "recommendation": "Review and expedite pending approval or inter-departmental NOC processes. Escalate to concerned department head if delay exceeds 90 days.",
        "priority": "HIGH",
        "responsible_role": "STATE_OFFICER",
    },
    {
        "condition": lambda p: p.get("legal_dispute_count", 0) >= 2 or p.get("legal_dispute_status") == "Active Stay",
        "risk_driver": "Active Legal Disputes / Judicial Stay",
        "recommendation": "Route unresolved legal matters to the designated legal cell. Ensure all compensation hearings are scheduled with due notice to affected parties.",
        "priority": "HIGH",
        "responsible_role": "STATE_OFFICER",
    },
    {
        "condition": lambda p: p.get("compensation_progress_pct", 100) < 40,
        "risk_driver": "Compensation Disbursement Lag",
        "recommendation": "Review pending compensation disbursement actions. Verify bank account seeding for affected families and initiate RTGS release.",
        "priority": "HIGH",
        "responsible_role": "DISTRICT_OFFICER",
    },
    {
        "condition": lambda p: p.get("documentation_completion_pct", 100) < 60,
        "risk_driver": "Incomplete Documentation",
        "recommendation": "Initiate documentation drive for incomplete land title verification, mutation records, and survey demarcation reports.",
        "priority": "MEDIUM",
        "responsible_role": "DISTRICT_OFFICER",
    },
    {
        "condition": lambda p: p.get("rehabilitation_progress_pct", 100) < 35,
        "risk_driver": "Rehabilitation & Resettlement Delay",
        "recommendation": "Review R&R implementation: allotment of alternative land/housing, relocation timelines, and livelihood restoration packages for displaced families.",
        "priority": "HIGH",
        "responsible_role": "DISTRICT_OFFICER",
    },
    {
        "condition": lambda p: p.get("possession_status") == "Not Commenced",
        "risk_driver": "Possession Not Commenced",
        "recommendation": "Conduct joint inspection with Revenue Department and coordinate with project authority for land handover ceremonies.",
        "priority": "MEDIUM",
        "responsible_role": "DISTRICT_OFFICER",
    },
    {
        "condition": lambda p: p.get("stakeholder_responsiveness_score", 10) < 4.0,
        "risk_driver": "Low Stakeholder Responsiveness",
        "recommendation": "Schedule structured community consultation sessions with Gram Sabha, local leaders, and affected family representatives to address grievances.",
        "priority": "MEDIUM",
        "responsible_role": "DISTRICT_OFFICER",
    },
    {
        "condition": lambda p: p.get("approval_status") == "Pending Inter-Departmental NOC",
        "risk_driver": "Pending Inter-Departmental NOC",
        "recommendation": "Follow up with each nodal officer in the inter-departmental committee. Arrange a coordination meeting chaired by the district collector.",
        "priority": "HIGH",
        "responsible_role": "STATE_OFFICER",
    },
]


def generate_recommendations(project_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Generates traceable decision-support recommendations based on project risk drivers.
    Per Permanent Rule 23: recommendations trace strictly to risk drivers.
    Per Permanent Rule 15: never invents government procedures.
    """
    results = []
    for rule in _RULES:
        try:
            if rule["condition"](project_data):
                results.append({
                    "risk_driver": rule["risk_driver"],
                    "condition": "Threshold rule triggered on current project data.",
                    "recommendation_text": rule["recommendation"],
                    "priority": rule["priority"],
                    "responsible_role": rule["responsible_role"],
                })
        except Exception:
            continue
    return results
