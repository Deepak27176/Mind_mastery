
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional

class TokenRequest(BaseModel):
    username: str
    password: str

class EmailVerifyRequest(BaseModel):
    otp: str
    otp_token: str
    count: int = 10

    @field_validator('otp')
    def otp_must_be_six_digits(cls, v):
        if len(v) != 6:
            raise ValueError('OTP must be 6 digits')
        return v

class FileUploadRequest(BaseModel):
    generation_type : str
    deck_id : str
    count : int = 10

    @field_validator('generation_type')
    def validate_generation_type(cls, v):
        allowed_generations = ['flashcards', 'mcqs', 'concepts', 'qna']
        if v.lower() not in allowed_generations:
            raise ValueError(f"Allowed value for generation type are {', '.join(allowed_generations)}")
        return v.lower()

class ProgressData(BaseModel):
    deck_id: str
    favourable_points: int
    total_points: int
    unfavourable_points: int
    answered_questions: Optional[set]

class ProgressUpdateData(BaseModel):
    progress_id: str
    deck_id: str
    answered_questions: Optional[set]
    favourable_points: int
    unfavourable_points: int

class ImprovementRequest(BaseModel):
    deck_id: str
    type: str
    type_id: str
    level: int

class NewPasswordRequest(BaseModel):
    new_password: str

class RegisterRequest(BaseModel):
    first_name: str
    last_name: Optional[str]
    username: str
    email: EmailStr
    password: str
    phone_number: Optional[str]
    institute: Optional[str]

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class DeckCreate(BaseModel):
    name: str
    description: Optional[str] = None

class FlashcardCreate(BaseModel):
    front: str
    back: str
    deck_id: str
    justificatoion: Optional[str]

class QnACreateData(BaseModel):
    deck_id: str
    question: str
    justification: Optional[str] = ""
    correct_answer: str
    is_case_based: bool

class MCQCreateData(BaseModel):
    deck_id: str
    question: str
    correct_answer: str
    options: list
    justification: Optional[str] = ""
    is_case_based: bool

# =================================
# Query Parameters Models
# =================================

class FlashcardQueryParams(BaseModel):
    deck_id: Optional[str] = None
    practice: Optional[bool] = False


