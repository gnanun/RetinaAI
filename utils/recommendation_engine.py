from __future__ import annotations

from typing import Any

from config import DR_CLASSES


DEFAULT_RULES = {
    "No DR": {
        "action": "Continue routine diabetic eye screening and regular diabetes care.",
        "specialist": "Ophthalmologist or optometrist with diabetic eye-care experience",
        "urgency": "Routine",
        "reason": "No DR class was the highest model output.",
    },
    "Mild DR": {
        "action": "Arrange routine ophthalmologist review and continue monitoring.",
        "specialist": "Ophthalmologist",
        "urgency": "Routine",
        "reason": "The mild-DR grade warrants professional monitoring.",
    },
    "Moderate DR": {
        "action": "Arrange timely ophthalmologist assessment.",
        "specialist": "Ophthalmologist",
        "urgency": "Prompt",
        "reason": "The moderate-DR grade warrants timely review.",
    },
    "Severe DR": {
        "action": "Seek prompt ophthalmologist assessment.",
        "specialist": "Retina specialist or ophthalmologist",
        "urgency": "Prompt",
        "reason": "The severe-DR grade warrants prompt specialist review.",
    },
    "Proliferative DR": {
        "action": "Seek urgent assessment by an ophthalmologist or retina specialist.",
        "specialist": "Retina specialist",
        "urgency": "Urgent",
        "reason": "The proliferative-DR grade may indicate sight-threatening disease.",
    },
}


def recommend_next_steps(
    grade: str,
    *,
    image_quality_status: str = "unknown",
    uncertain: bool = False,
    missing_eye: bool = False,
    rules: dict[str, dict[str, str]] | None = None,
) -> dict[str, Any]:
    if grade not in DR_CLASSES:
        raise ValueError("Unknown DR grade.")
    active_rules = rules or DEFAULT_RULES
    rule = active_rules[grade]

    if image_quality_status.lower() in {"needs_review", "failed", "inadequate"}:
        return {
            "interpretation": "The image quality is inadequate for a confident screening interpretation.",
            "action": "Repeat retinal imaging and arrange professional examination.",
            "specialist": "Ophthalmologist or retinal screening centre",
            "urgency": "Prompt",
            "reason": "Image quality overrides the model grade.",
            "followup_status": "Repeat imaging required",
        }
    if missing_eye:
        return {
            "interpretation": "The assessment is incomplete because an expected eye image is missing.",
            "action": "Acquire the missing eye image and repeat the bilateral assessment.",
            "specialist": "Ophthalmologist or retinal screening centre",
            "urgency": "Prompt",
            "reason": "A missing image must not be interpreted as a normal result.",
            "followup_status": "Incomplete examination",
        }
    if uncertain:
        return {
            "interpretation": "The AI result is uncertain or inconclusive.",
            "action": "Arrange professional review and repeat imaging if indicated.",
            "specialist": "Ophthalmologist or retina specialist",
            "urgency": "Prompt",
            "reason": "The model probability or reliability threshold is not sufficient for a confident output.",
            "followup_status": "Professional review required",
        }

    return {
        "interpretation": f"AI screening output: {grade}.",
        "action": rule["action"],
        "specialist": rule["specialist"],
        "urgency": rule["urgency"],
        "reason": rule["reason"],
        "followup_status": "Referral/follow-up to be confirmed",
    }
