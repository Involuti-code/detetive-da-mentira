from pydantic import BaseModel, Field


class StartSessionRequest(BaseModel):
    case_id: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)


class NotesRequest(BaseModel):
    notes: str = Field(default="", max_length=10000)


class VerdictRequest(BaseModel):
    accusation: str = Field(..., min_length=10, max_length=5000)
