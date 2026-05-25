from pydantic import BaseModel

class SentimentRequest(BaseModel):
    text: str

class SentimentResponse(BaseModel):
    sentiment: str
    confidence: float

class HistoryResponse(BaseModel):
    id: int
    text: str
    sentiment: str
    confidence: float

    class Config:
        orm_mode = True