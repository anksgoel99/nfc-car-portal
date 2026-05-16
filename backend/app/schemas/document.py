from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime, date

class DocumentOut(BaseModel):
    id: int
    doc_type: str
    filename: str
    file_path: str
    expiry_date: date | None  # <-- 🔥 Add this line
    uploaded_at: datetime

    class Config:
        orm_mode = True

class DocumentUploadRequest(BaseModel):
    doc_type: Literal["RC", "PUC", "INSURANCE"] = Field(..., description="Allowed: RC, PUC, INSURANCE")
