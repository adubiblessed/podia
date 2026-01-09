from pydantic import BaseModel
from typing import Optional

class AudioSchema(BaseModel):
    # title : str
    id : str
    duration : Optional[int] = None 
    filename: str
    original_filename: str
    file_path: str
    file_size: int
    content_type: str
    uploaded_at: str


class AudioResponse(BaseModel):
    status: str
    message: str
    data: list[AudioSchema]