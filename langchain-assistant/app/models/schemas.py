from typing import Optional, List, Dict, Any
from pydantic import BaseModel, validator, Field
from datetime import datetime

class ChatRequest(BaseModel):
    chat_id: str
    message: str

    @validator('chat_id')
    def validate_chat_id(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('chat_id cannot be empty')
        if len(v) > 100:
            raise ValueError('chat_id cannot exceed 100 characters')
        return v.strip()

    @validator('message')
    def validate_message(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('message cannot be empty')
        if len(v) > 5000:
            raise ValueError('message cannot exceed 5000 characters')
        return v.strip()

class ChatResponse(BaseModel):
    response: str
    query_executed: Optional[str] = None
    success: bool = True
    error: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    
    model_config = {"json_encoders": {datetime: lambda v: v.isoformat()}}

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: str
    query_executed: Optional[str] = None

class ChatHistory(BaseModel):
    chat_id: str
    messages: List[ChatMessage]
    total_messages: int

class HealthResponse(BaseModel):
    status: str
    database_connected: bool
    redis_connected: bool
    timestamp: datetime = Field(default_factory=datetime.now)
    
    model_config = {"json_encoders": {datetime: lambda v: v.isoformat()}}

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    
    model_config = {"json_encoders": {datetime: lambda v: v.isoformat()}}