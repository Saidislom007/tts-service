from pydantic import BaseModel

class TTSRequest(BaseModel):
    text: str
    speaker: str | None = None
