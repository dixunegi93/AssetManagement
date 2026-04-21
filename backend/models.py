"""Pydantic models for AssetManagement Backend"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# ==================== Chat Models ====================

class ChatMessage(BaseModel):
    """Represents a chat message between user and assistant"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    response: str
    session_id: str
    sources: Optional[List[str]] = None  # Data sources used
    analysis: Optional[Dict[str, Any]] = None  # Structured analysis data


# ==================== Cache Models ====================

class CacheMetadata(BaseModel):
    """Metadata for cached data"""
    key: str
    created_at: datetime
    expires_at: datetime
    data_type: str
    source: str = "api"


class CacheEntry(BaseModel):
    """Cached data entry"""
    metadata: CacheMetadata
    data: Dict[str, Any]


# ==================== WebSocket Models ====================

class WSMessage(BaseModel):
    """WebSocket message format"""
    type: str  # "chat", "status", "error", "data"
    content: Any
    session_id: str
    timestamp: datetime = Field(default_factory=datetime.now)