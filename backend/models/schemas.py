"""
Pydantic veri modelleri.
API istek/yanıt şemaları.
"""

from typing import Optional
from pydantic import BaseModel, Field


class FamilyMember(BaseModel):
    name: str
    age: int
    category: str
    health_conditions: list[str] = Field(default_factory=list)
    special_needs: str = ""


class EmergencyContact(BaseModel):
    name: str
    phone: str
    relationship: Optional[str] = None
    priority: int = 0


class BagItem(BaseModel):
    item_name: str
    category: str
    quantity: float
    unit: str = "adet"
    expiry_date: Optional[str] = None
    is_available: bool = False


class ChatMessage(BaseModel):
    message: str
    lat: Optional[float] = None
    lon: Optional[float] = None


class DrillEvaluation(BaseModel):
    scenario_id: str
    user_actions: list[str]
