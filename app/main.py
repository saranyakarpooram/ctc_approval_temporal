from fastapi import FastAPI, HTTPException
from app.db import init_db
from app.models import Candidate
from app.schemas import CandidateCreate, CandidateOut
from temporalio.client import Client
import asyncio

app = FastAPI()
app.temporal_client = None

@app.on_event("startup")
async def startup():
    await init_db()
    
    try:
        app.temporal_client = await Client.connect("localhost:7233")
        app.logger = getattr(app, "logger", None)
        print("Connected to Temporal at localhost:7233")
    except Exception as exc:
        app.temporal_client = None
        print("Warning: could not connect to Temporal (is server running?):", exc)

@app.post("/candidates/", response_model=CandidateOut)
async def create_candidate(candidate: CandidateCreate):
    c = await Candidate.create(**candidate.model_dump())
    if app.temporal_client:
        try:
            await app.temporal_client.start_workflow(
                app.workflows.CTCApprovalWorkflow.run,
                c.id,
                id=f"ctc-{c.id}",
                task_queue="ctc-approval",
            )
        except Exception as exc:
            print("Warning: failed to start workflow:", exc)
    else:
        print("Temporal client not available, created candidate but workflow not started.")
    return c

@app.get("/candidates/{candidate_id}", response_model=CandidateOut)
async def get_candidate(candidate_id: int):
    candidate = await Candidate.get_or_none(id=candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate
@app.patch("/candidates/{candidate_id}/hr", response_model=CandidateOut)
async def hr_approve(candidate_id: int, approval: bool):
    candidate = await Candidate.get_or_none(id=candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    if candidate.final_status == "Rejected":
        raise HTTPException(status_code=400, detail="Already rejected")
    candidate.hr_approved = approval
    if not approval:
        candidate.final_status = "Rejected"
    else:
        candidate.final_status = "Pending"
    await candidate.save()
    return candidate
@app.patch("/candidates/{candidate_id}/tech", response_model=CandidateOut)
async def tech_approve(candidate_id: int, approval: bool):
    candidate = await Candidate.get_or_none(id=candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    if not candidate.hr_approved:
        raise HTTPException(status_code=400, detail="HR approval required first")
    if candidate.final_status == "Rejected":
        raise HTTPException(status_code=400, detail="Already rejected")
    candidate.tech_lead_approved = approval
    if not approval:
        candidate.final_status = "Rejected"
    else:
        candidate.final_status = "Pending"
    await candidate.save()
    return candidate

@app.patch("/candidates/{candidate_id}/ceo", response_model=CandidateOut)
async def ceo_approve(candidate_id: int, approval: bool):
    candidate = await Candidate.get_or_none(id=candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    if not candidate.tech_lead_approved:
        raise HTTPException(status_code=400, detail="Tech Lead approval required first")
    if candidate.final_status == "Rejected":
        raise HTTPException(status_code=400, detail="Already rejected")
    candidate.ceo_approved = approval
    if not approval:
        candidate.final_status = "Rejected"
    else:
        candidate.final_status = "Selected"
    await candidate.save()
    return candidate
