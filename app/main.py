from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Emergency Care Navigation API",
    description=(
        "Provides non-diagnostic guidance for emergency preparedness, "
        "insurance compatibility education, and facility discovery."
    ),
    version="0.1.0",
)


class InsuranceCard(BaseModel):
    payer_name: Optional[str] = Field(
        None,
        description=(
            "Name of the payer on the member's card. This API does not verify "
            "the value against a live network."
        ),
    )
    plan_name: Optional[str] = Field(None, description="Plan or product name from the card.")
    member_id: Optional[str] = Field(
        None,
        description=(
            "Member identifier from the card. Only send if the member consents; "
            "the API does not persist identifiers."
        ),
    )
    bin: Optional[str] = Field(None, description="Bank Identification Number (BIN) on the card.")
    pcn: Optional[str] = Field(None, description="Processor Control Number (PCN) on the card.")
    group: Optional[str] = Field(None, description="Group number from the card.")
    uninsured: bool = Field(
        False,
        description=(
            "Set to true when no active coverage is available. Enables EMTALA and "
            "self-pay guidance."
        ),
    )


class EligibilityChecklist(BaseModel):
    disclaimer: str
    recommended_steps: List[str]
    data_minimization: List[str]
    payer_contacts: List[str]


class FacilitySearchResult(BaseModel):
    location_query: str
    notes: List[str]
    emergency_resources: List[str]


PRIORITY_PAYERS = [
    "UnitedHealthcare",
    "Anthem / Blue Cross Blue Shield (state plans)",
    "Aetna / CVS",
    "Cigna",
    "Humana",
    "Kaiser (regional)",
    "Medicare",
    "Medicaid (state-specific)",
]

CRISIS_LINES = {
    "911": "Call immediately for life-threatening emergencies.",
    "988": "Call or text the Suicide & Crisis Lifeline for mental health crises.",
    "Poison Control": "Call 1-800-222-1222 for poisoning concerns.",
}


@app.get("/health")
async def healthcheck():
    return {"status": "ok"}


@app.get("/emergency/resources")
async def emergency_resources():
    return {
        "disclaimer": (
            "For medical emergencies, call 911 immediately. This service provides "
            "general education and does not diagnose, treat, or replace professional care."
        ),
        "resources": CRISIS_LINES,
        "pre_arrival_checklist": [
            "Government ID (if available), insurance card, medication list, allergies, and emergency contact.",
            "Do not delay calling 911 for severe symptoms (chest pain, trouble breathing, stroke signs, severe bleeding).",
            "If safe, bring current medication bottles or photos of labels for clinicians.",
            "Use geolocation only with consent; otherwise provide ZIP code or city for facility lookup.",
        ],
    }


@app.get("/payers/prioritized")
async def prioritized_payers():
    return {"priority_order": PRIORITY_PAYERS}


@app.post("/insurance/eligibility-check", response_model=EligibilityChecklist)
async def insurance_eligibility(card: InsuranceCard):
    if card.uninsured and any([card.member_id, card.plan_name, card.payer_name]):
        raise HTTPException(
            status_code=400,
            detail="When uninsured=true, member and plan identifiers should be omitted to preserve privacy.",
        )

    disclaimer = (
        "This endpoint does not perform real-time eligibility or network verification. "
        "Use it to generate a user-facing checklist before contacting payers or facilities."
    )

    recommended_steps = [
        "Call 911 for any life-threatening emergency before considering network status.",
        "Ask the facility if they accept your plan and are in-network for emergency services.",
        "If time allows, call the payer number on the card to confirm emergency coverage and copay/coinsurance.",
        "If telehealth is appropriate and safe, use your plan's telehealth option or a licensed clinician.",
    ]

    if card.uninsured:
        recommended_steps.extend(
            [
                "Inform registration you are uninsured; emergency stabilization is required under EMTALA.",
                "Request a good-faith estimate for non-emergent services when possible.",
                "Ask about financial assistance or charity care programs before discharge.",
            ]
        )
    else:
        recommended_steps.extend(
            [
                "Have your plan name, member ID, BIN/PCN, and group number ready for payer calls.",
                "Document any reference numbers from payer or facility conversations for follow-up.",
                "Verify whether the facility is in-network and whether prior authorization is required for admission.",
            ]
        )

    data_minimization = [
        "Collect only the minimum identifiers needed for payer calls (plan name, member ID, group).",
        "Do not persist member identifiers after generating the checklist; purge transient logs.",
        "Use encryption in transit (TLS) and restrict access to configuration secrets and audit logs.",
    ]

    payer_contacts = (
        [
            f"Call the number on the back of the {card.payer_name or 'insurance'} card to confirm emergency benefits.",
            "Ask the payer to provide in-network emergency departments near the user's location.",
        ]
        if not card.uninsured
        else [
            "If no insurance, contact the hospital's financial counseling desk for payment options and assistance programs.",
        ]
    )

    return EligibilityChecklist(
        disclaimer=disclaimer,
        recommended_steps=recommended_steps,
        data_minimization=data_minimization,
        payer_contacts=payer_contacts,
    )


@app.get("/facilities/search", response_model=FacilitySearchResult)
async def facilities_search(location: str = Field(..., description="City, state, or ZIP code")):
    notes = [
        "Use geolocation only with explicit consent; otherwise rely on ZIP or city search.",
        "Confirm the facility has an emergency department and ask about in-network status when possible.",
        "For rural areas, provide the nearest emergency-capable hospital and EMS contact if available.",
    ]
    emergency_resources = [
        "Dial 911 for immediate emergencies.",
        "Dial 988 for mental health crises.",
        "Call 1-800-222-1222 for Poison Control.",
    ]

    return FacilitySearchResult(
        location_query=location,
        notes=notes,
        emergency_resources=emergency_resources,
    )
