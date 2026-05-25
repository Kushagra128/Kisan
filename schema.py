from pydantic import BaseModel, Field
from typing import Optional


class CropQuestionBase(BaseModel):
    id: int
    problem: str
    solution: str
    cropname: str


class CropQuestion(CropQuestionBase):
    similarity_score: Optional[float] = None
    search_method: Optional[str] = None
    detected_crop: Optional[str] = None

    class Config:
        from_attributes = True


class SearchRequest(BaseModel):
    q: str = Field(..., min_length=1, description="Search query in Hindi or English")


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    database_connected: bool
    voice_model_loaded: bool = False


class VoiceResponse(BaseModel):
    transcript: str
    success: bool
    message: Optional[str] = None
