from pydantic import BaseModel
from typing import List


class ContactResponse(BaseModel):
    """Contact information response"""
    primaryContactId: int
    emails: List[str]
    phoneNumbers: List[str]
    secondaryContactIds: List[int]

    class Config:
        from_attributes = True


class IdentifyResponse(BaseModel):
    """Response payload for identify endpoint"""
    contact: ContactResponse

    class Config:
        from_attributes = True
