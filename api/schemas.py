from typing import List, Optional
from pydantic import BaseModel, Field, constr, HttpUrl, field_validator

#questionary to domain from user
class DomainRequest(BaseModel):
    business_name: str = Field(..., min_length=2, max_length=60, pattern =r"^[A-Za-z0-9' -]+$", description='Name  of business or brand.')
    product: str = Field(..., min_length=2, max_length=120,  description='Product or business service.')
    audience: str = Field(..., min_length=2,max_length=120, description='Target audience. ')
    keywords: Optional[List[constr(min_length=2, max_length=20, pattern=r"^[A-Za-z]+$")]] = Field(
        default_factory=list,
        description="Keywords to include in the domain (Latin only)."
    )
    style: str = Field(..., description='Desired style: creative | serious | minimalist | youthful | expert | premium')
    preferred_tlds: Optional[List[str]] = Field(
        default_factory= lambda: ['.com', '.ie', '.co', '.store', '.online'],
        description='Desired domain.'
    )

#questionary to analyze competitors from user
class AnalyzeRequest(BaseModel):
    domain: DomainRequest
    competitor_urls: List[HttpUrl] = Field(..., min_items=1, description='List of competitor site Urls.')
    site_context_optional: Optional[str] = Field(None, description='Short description of the planned site.')

    @field_validator("competitor_urls")
    @classmethod
    def normalize_and_dedup(cls, v: List[HttpUrl]) -> List[HttpUrl]:
        unique_urls = list(dict.fromkeys([str(url).strip().lower() for url in v]))
        return unique_urls