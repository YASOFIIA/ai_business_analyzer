from typing import List, Optional
from fastapi import FastAPI
from pydantic import BaseModel, Field, constr

app = FastAPI()

#questionary for user
class DomainRequest(BaseModel):
    business_name: str = Field(..., min_length=2, max_length=60, regex=r"^[A-Za-z0-9' -]+$", description='Name  of business or brand.')
    product: str = Field(..., min_length=2, max_length=120,  description='Product or business service.')
    audience: str = Field(..., min_length=2,max_length=120, description='Target audience. ')
    keywords: Optional[List[constr(min_length=2, max_length=20, regex=r"^[A-Za-z]+$")]] = Field(
        default=[],
        description="Keywords to include in the domain (Latin only)."
    )
    style: str = Field(..., description='Desired style: creative | serious | minimalist | youthful | expert | premium')
    preferred_tlds: Optional[List[str]] = Field(
        default=['.com', '.ie', '.co', '.store', '.online'],
        description='Desired domain.'
    )