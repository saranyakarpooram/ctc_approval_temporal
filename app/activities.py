import asyncio
from typing import Literal
from temporalio import activity
from app.models import Candidate

POLL_INTERVAL = 2 


@activity.defn
async def wait_for_hr(candidate_id: int) -> Literal["Approved", "Rejected"]:
    """
    Poll candidate row until hr_approved or final_status == 'Rejected'.
    """
    while True:
        candidate = await Candidate.get(id=candidate_id)
        if candidate.final_status == "Rejected":
            return "Rejected"
        if candidate.hr_approved:
            return "Approved"
        await asyncio.sleep(POLL_INTERVAL)


@activity.defn
async def wait_for_tech(candidate_id: int) -> Literal["Approved", "Rejected"]:
    while True:
        candidate = await Candidate.get(id=candidate_id)
        if candidate.final_status == "Rejected":
            return "Rejected"
        if candidate.tech_lead_approved:
            return "Approved"
        await asyncio.sleep(POLL_INTERVAL)


@activity.defn
async def wait_for_ceo(candidate_id: int) -> Literal["Approved", "Rejected"]:
    while True:
        candidate = await Candidate.get(id=candidate_id)
        if candidate.final_status == "Rejected":
            return "Rejected"
        if candidate.ceo_approved:
            return "Approved"
        await asyncio.sleep(POLL_INTERVAL)
