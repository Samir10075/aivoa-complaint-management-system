from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import io
from pypdf import PdfReader

from app.database import get_db
from app.models.complaint import Complaint
from app.models.schemas import ExtractRequest, ComplaintFields, ComplaintOut
from app.agents.complaint_agent import run_complaint_extraction

router = APIRouter(prefix="/complaints", tags=["complaints"])


@router.post("/extract", response_model=ComplaintFields)
def extract_from_text(payload: ExtractRequest):
    """
    Takes raw pasted text (e.g. a customer email) and runs it through the
    LangGraph + Groq pipeline. Returns the fields the frontend uses to
    auto-populate the 'Log Customer Complaint' form.
    """
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="text must not be empty")

    try:
        fields = run_complaint_extraction(payload.text)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI extraction failed: {e}")

    return ComplaintFields(**fields)


@router.post("/extract-file", response_model=ComplaintFields)
async def extract_from_file(file: UploadFile = File(...)):
    """
    Same as /extract, but the source is an uploaded file (PDF, TXT, or EML).
    Text is pulled out of the file first, then passed to the same AI pipeline.
    No production-grade OCR here (not required per the assignment) — this
    handles plain text extraction only, which covers typed PDFs and text files.
    """
    contents = await file.read()
    filename = (file.filename or "").lower()

    if filename.endswith(".pdf"):
        try:
            reader = PdfReader(io.BytesIO(contents))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Could not read PDF: {e}")
    else:
        # .txt, .eml, and anything else: treat as plain text
        try:
            text = contents.decode("utf-8", errors="ignore")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Could not read file: {e}")

    if not text.strip():
        raise HTTPException(status_code=400, detail="No readable text found in file")

    try:
        fields = run_complaint_extraction(text)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI extraction failed: {e}")

    return ComplaintFields(**fields)


@router.post("", response_model=ComplaintOut)
def save_complaint(payload: ComplaintFields, db: Session = Depends(get_db)):
    """Saves a (possibly user-edited) complaint to the database — this is what
    'Commit to QMS Ledger' / 'Save Complaint' calls in the frontend."""
    complaint = Complaint(**payload.model_dump())
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    return complaint


@router.get("", response_model=List[ComplaintOut])
def list_complaints(db: Session = Depends(get_db)):
    """Lists all saved complaints, most recent first."""
    return db.query(Complaint).order_by(Complaint.id.desc()).all()


@router.get("/{complaint_id}", response_model=ComplaintOut)
def get_complaint(complaint_id: int, db: Session = Depends(get_db)):
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return complaint
