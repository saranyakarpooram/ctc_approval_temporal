from pydantic import BaseModel

class CandidateCreate(BaseModel):
    name: str
    ctc_proposed: float

class CandidateOut(BaseModel):
    id: int
    name: str
    ctc_proposed: float
    hr_approved: bool
    tech_lead_approved: bool
    ceo_approved: bool
    final_status: str

    model_config = {"from_attributes": True}  
