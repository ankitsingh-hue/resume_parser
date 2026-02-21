from pydantic import BaseModel
from typing import Dict, Any


class ResumeResponse(BaseModel):
    status: str
    base64_generated: bool
    parsed_resume: Dict[str, Any]