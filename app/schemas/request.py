from pydantic import BaseModel
from typing import Optional


class IdentifyRequest(BaseModel):
    """Request payload for identify endpoint"""
    email: Optional[str] = None
    phoneNumber: Optional[str] = None

    class Config:
        from_attributes = True
