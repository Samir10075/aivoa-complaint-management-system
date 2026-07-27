from pydantic import BaseModel, field_validator
from typing import Optional, Union
from datetime import datetime


class ExtractRequest(BaseModel):
    """Body for POST /complaints/extract when the user pastes raw text/email."""
    text: str


class ComplaintFields(BaseModel):
    """
    This is the shape the LLM must return, and also the shape the frontend
    form fills itself with. Every field is Optional because the AI may not
    find every field in a given complaint (e.g. no expiry date mentioned).
    """
    complaint_source: Optional[str] = None
    customer_name: Optional[str] = None
    product_name: Optional[str] = None
    product_strength: Optional[str] = None
    batch_lot_number: Optional[str] = None
    manufacturing_date: Optional[str] = None
    expiry_date: Optional[str] = None
    quantity_affected: Optional[Union[str, int, float]] = None
    complaint_type: Optional[str] = None
    complaint_date: Optional[str] = None
    complaint_description: Optional[str] = None
    initial_severity: Optional[str] = None
    priority: Optional[str] = None
    suggested_next_action: Optional[str] = None
    initial_risk_assessment: Optional[str] = None

    @field_validator("quantity_affected", mode="after")
    @classmethod
    def coerce_to_string(cls, v):
        # The LLM sometimes returns numbers (e.g. 12) instead of text
        # (e.g. "12 capsules"). Normalize to string either way so the
        # frontend always receives consistent text for form fields.
        if v is None:
            return v
        return str(v)


class ComplaintOut(ComplaintFields):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

        