from app.db.database import engine
from app.db.models import User, Deck, Flashcard, MCQ, QnA, Progress, Concept, Referral, Improvement, Base

def create_tables():
    # Create all tables defined in models
    Base.metadata.create_all(bind=engine)
    print("All tables created successfully.")

if __name__ == "__main__":
    create_tables()

