from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app.database import Base


class Complaint(Base):
    """
    Maps 1:1 to the fields on the 'Log Customer Complaint' form in the reference UI.
    Grouped the same way the screenshot groups them:
    1. Origin & customer details
    2. Product & batch identification
    3. Complaint details
    4. Initial assessment & priority
    """
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)

    # 1. Origin & customer details
    complaint_source = Column(String(100))   # e.g. Pharmacy, Distributor, Patient
    customer_name = Column(String(200))

    # 2. Product & batch identification
    product_name = Column(String(200))
    product_strength = Column(String(100))
    batch_lot_number = Column(String(100))
    manufacturing_date = Column(String(50))  # kept as string: source docs give partial dates like "March 2026"
    expiry_date = Column(String(50))
    quantity_affected = Column(String(100))

    # 3. Complaint details
    complaint_type = Column(String(100))     # e.g. Foreign Matter Contamination
    complaint_date = Column(String(50))
    complaint_description = Column(Text)

    # 4. Initial assessment & priority (AI-suggested, editable by user)
    initial_severity = Column(String(50))    # Critical / Major / Minor
    priority = Column(String(50))
    suggested_next_action = Column(Text)
    initial_risk_assessment = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
