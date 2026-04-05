from pydantic import BaseModel, field_validator


class PhoneCreate(BaseModel):
    raw_transcript: str
    parsed_number: str
    language: str = "en"

    @field_validator("parsed_number")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        if not v.isdigit() or len(v) != 10 or v[0] not in "6789":
            raise ValueError(
                "Must be exactly 10 digits starting with 6-9 (Indian mobile format)"
            )
        return v

    @field_validator("language")
    @classmethod
    def validate_language(cls, v: str) -> str:
        if v not in ("en", "hi", "mixed"):
            raise ValueError("Language must be 'en', 'hi', or 'mixed'")
        return v


class PhoneResponse(BaseModel):
    id: int
    raw_transcript: str
    parsed_number: str
    language: str
    collected_at: str
