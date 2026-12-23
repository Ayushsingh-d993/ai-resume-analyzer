
from typing import List, Optional
from enum import Enum
from pydantic import BaseModel

class ExperienceLevel(str, Enum):
    FRESHER = "fresher"
    ENTRY_LEVEL = "entry level"
    JUNIOR = "junior"
    MID_LEVEL = "mid level"
    SENIOR = "senior"
    LEAD = "lead"

class JobSearchRequest(BaseModel):
    job_title: str
    location: str = "India"
    experience_level: Optional[ExperienceLevel] = None
    remote_only: bool = False

class JobListing(BaseModel):
    job_title: str
    company_name: str
    location: str
    job_description: str
    employment_type: Optional[str] = None
    experience_level: Optional[str] = None
    job_url: str
    source: str = "JSearch"

class JobSearchResponse(BaseModel):
    total_jobs: int
    jobs: List[JobListing]
