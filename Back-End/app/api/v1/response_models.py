from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional, List
from app.db.models import User, Deck, Flashcard, UUID

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class UserResponse(BaseModel):
    id: str
    username: str
    email: EmailStr

    class Config:
        from_attributes = True

class UserResponse(BaseModel):
    id: str
    username: str

class DeckResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    owner: str
    flashcards: list

    model_config = ConfigDict(arbitrary_types_allowed=True, from_attributes=True)
    # class Config:
    #     from_attributes = True

class FlashcardResponse(BaseModel):
    id: str
    front: str
    back: str
    justificatoion: Optional[str]

    class Config:
        from_attributes = True

class DeckFlashcardResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    owner: str
    flashcards: List[FlashcardResponse] = []

    class Config:
        from_attributes = True