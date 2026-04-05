from fastapi import APIRouter, HTTPException

from src.api.models import PhoneCreate, PhoneResponse
from src.db import repository

router = APIRouter(prefix="/api/phone", tags=["phone"])


@router.post("", response_model=PhoneResponse, status_code=201)
async def create_phone(phone: PhoneCreate):
    phone_id = await repository.save_phone(
        phone.raw_transcript, phone.parsed_number, phone.language
    )
    return PhoneResponse(
        id=phone_id,
        raw_transcript=phone.raw_transcript,
        parsed_number=phone.parsed_number,
        language=phone.language,
        collected_at="",
    )


@router.get("", response_model=list[PhoneResponse])
async def list_phones():
    phones = await repository.list_phones()
    return [PhoneResponse(**p) for p in phones]


@router.delete("/{phone_id}")
async def delete_phone(phone_id: int):
    deleted = await repository.delete_phone(phone_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Phone number not found")
    return {"message": "Phone number deleted"}
