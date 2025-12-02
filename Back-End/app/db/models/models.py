from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.db.database import Base
import ast

# --- User Table Model ---
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=True)
    username = Column(String, unique=True, nullable=False, index=True)
    phone_number = Column(String, nullable=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    password = Column(String, nullable=False)
    institute = Column(String, nullable=False)
    time = Column(DateTime, default=datetime.utcnow)

    # Define the relationship here, with back_populates for bidirectional relationship
    decks = relationship("Deck", back_populates="user", cascade="all, delete-orphan")

    # Define the relationship with Progress
    progress = relationship("Progress", back_populates="user", cascade="all, delete-orphan")

    # Define the relationship with Improvement
    improvements = relationship("Improvement", back_populates="user", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": str(self.id),
            "first_name": self.first_name,
            "last_name": self.last_name,
            "username": self.username,
            "email": self.email,
            "institute": self.institute,
        }
    
    def __repr__(self):
        return f"User(id={self.id}, username={self.username}, email={self.email})"
    


# --- Deck Table Model ---
class Deck(Base):
    __tablename__ = "decks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    stream = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    time = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="decks")
    flashcards = relationship("Flashcard", back_populates="deck", cascade="all, delete-orphan")
    mcqs = relationship("MCQ", back_populates="deck", cascade="all, delete-orphan")
    qnas = relationship("QnA", back_populates="deck", cascade="all, delete-orphan")
    progress = relationship("Progress", back_populates="deck", cascade="all, delete-orphan")
    improvements = relationship("Improvement", back_populates="deck", cascade="all, delete-orphan")  # fixed

    def __repr__(self):
        return f"Deck(id={self.id}, user_id={self.user_id}, name={self.name})"
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "name": self.name,
            "stream": self.stream,
            "description": self.description,
        }
# --- Flashcard Table Model ---
class Flashcard(Base):
    __tablename__ = "flashcards"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    deck_id = Column(UUID(as_uuid=True), ForeignKey("decks.id"), nullable=False)
    front = Column(Text, nullable=False)
    back = Column(Text, nullable=False)
    justification = Column(Text, nullable=True)
    time = Column(DateTime, default=datetime.utcnow)

    # Define the relationship back to Deck
    deck = relationship("Deck", back_populates="flashcards")

    def __repr__(self):
        return f"Flashcard(id={self.id}, deck_id={self.deck_id}, front={self.front}, back={self.back})"
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "deck_id": str(self.deck_id),
            "front": self.front,
            "back": self.back,
            "justification": self.justification,
        }

# --- MCQ Table Model ---
class MCQ(Base):
    __tablename__ = "mcqs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    deck_id = Column(UUID(as_uuid=True), ForeignKey("decks.id"), nullable=False)
    question = Column(Text, nullable=False)
    options = Column(ARRAY(Text), nullable=False)
    correct_option = Column(Text, nullable=False)
    justification = Column(Text, nullable=True)
    time = Column(DateTime, default=datetime.utcnow)

    # Define the relationship back to Deck
    deck = relationship("Deck", back_populates="mcqs")

    def __repr__(self):
        return f"MCQ(id={self.id}, deck_id={self.deck_id}, question={self.question})"
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "deck_id": str(self.deck_id),
            "question": self.question,
            "options": self.options,
            "correct_option": self.correct_option,
            "justification": self.justification,
        }

# --- QnA Table Model ---
class QnA(Base):
    __tablename__ = "qnas"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    deck_id = Column(UUID(as_uuid=True), ForeignKey("decks.id"), nullable=False)
    question = Column(Text, nullable=False)
    justification = Column(Text, nullable=True)
    correct_answer = Column(Text, nullable=False)
    is_case_based = Column(Boolean, default=False)
    time = Column(DateTime, default=datetime.utcnow)

    # Define the relationship back to Deck
    deck = relationship("Deck", back_populates="qnas")

    def __repr__(self):
        return f"QnA(id={self.id}, deck_id={self.deck_id}, question={self.question})"
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "deck_id": str(self.deck_id),
            "question": self.question,
            "justification": self.justification,
            "correct_answer": self.correct_answer,
            "is_case_based": self.is_case_based,
        }

# --- Progress Table Model ---
class Progress(Base):
    __tablename__ = "progress"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    deck_id = Column(UUID(as_uuid=True), ForeignKey("decks.id"), nullable=False)
    favourable_points = Column(Integer, nullable=True)
    total_points = Column(Integer, nullable=True)
    unfavourable_points = Column(Integer, nullable=True)
    answered_questions = Column(Text, nullable=True, default="{}")
    time = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="progress")
    deck = relationship("Deck", back_populates="progress")

    def __repr__(self):
        return f"Progress(id={self.id}, user_id={self.user_id}, deck_id={self.deck_id})"
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "deck_id": str(self.deck_id),
            "favourable_points": self.favourable_points,
            "total_points": self.total_points,
            "unfavourable_points": self.unfavourable_points,
            "answered_questions": ast.literal_eval(self.answered_questions) if self.answered_questions != "{}" else set(),
        }


# --- Concept Table Model ---
class Concept(Base):
    __tablename__ = "concepts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=True)
    time = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"Concept(id={self.id}, name={self.name})"
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "content": self.content,
        }


# --- Referral Table Model ---
class Referral(Base):
    __tablename__ = "referrals"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    referred_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    referred_to = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    time = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"Referral(id={self.id}, referred_by={self.referred_by}, referred_to={self.referred_to})"
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "referred_by": str(self.referred_by),
            "referred_to": str(self.referred_to),
        }


# --- Improvement Table Model ---
class Improvement(Base):
    __tablename__ = "improvements"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    deck_id = Column(UUID(as_uuid=True), ForeignKey("decks.id"), nullable=False)  # new FK
    type = Column(String, nullable=False)  # ( MCQ / QnA / Flashcard )
    type_id = Column(UUID(as_uuid=True), nullable=False)  # ( MCQ id / QnA id / Flashcard id )
    level = Column(Integer, nullable=True)
    time = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="improvements")
    deck = relationship("Deck", back_populates="improvements")  # new relationship

    def __repr__(self):
        return f"Improvement(id={self.id}, user_id={self.user_id}, type={self.type})"
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "deck_id": str(self.deck_id),
            "type": self.type,
            "type_id": str(self.type_id),
            "level": self.level,
        }