from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db_session
from app.schemas.request import IdentifyRequest
from app.schemas.response import IdentifyResponse, ContactResponse
from app.services.identity_service import IdentityService

router = APIRouter(prefix="/api", tags=["identity"])


@router.post("/identify", response_model=IdentifyResponse)
def identify(
    request: IdentifyRequest, db: Session = Depends(get_db_session)
):
    """Identify and link customer contacts"""
    try:
        primary_contact, _ = IdentityService.reconcile(
            db, request.email, request.phoneNumber
        )
        response_data = IdentityService.build_response(db, primary_contact)
        return IdentifyResponse(contact=ContactResponse(**response_data))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
