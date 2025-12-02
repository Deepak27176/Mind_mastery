from fastapi import APIRouter, HTTPException, status, File, UploadFile, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import io

from app.bots.router import BotMaster
from app.db.postgres_queries import PostgresQueries, get_session
from app.core.security import verify_access_token, oauth2_scheme
from app.db.models import Flashcard, MCQ, QnA, Concept, User
from app.modules.text_extract import TextExtractor
from app.api.v1.request_models import FileUploadRequest

router = APIRouter()

# Dependency to get the PostgresQueries instance
def get_postgres_queries(session: Session = Depends(get_session)):
    return PostgresQueries(session)

# Dependency to get the current user from the token after verification
def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = verify_access_token(token)
        return payload
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

file_limit = 10  # in MB

@router.post("/file")
async def upload_file(
    request : FileUploadRequest,
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Endpoint to upload a file and process its content.

    Args:
        file (UploadFile): The uploaded file.

    Returns:
        JSONResponse: A response indicating success or failure.
    """
    user = db.get_by_id(User, user['id'])

    user_decks = [str(i) for i in user.decks]
    if request.deck_id not in user_decks:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Deck does not belong to user",
        )
    
    # Further Limits for the user to generate the content can be added here.

    try:
        file_size = 0
        file_type = file.content_type

        for chunk in file.file:  # Read the file in chunks
            file_size += len(chunk)
            if file_size > file_limit * 1024 * 1024:  # Check if the file size exceeds the limit
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="File size exceeds the allowed limit of 10 MB.",
                )

        file.file.seek(0)
        file_content = await file.read()
        pdf_file = io.BytesIO(file_content)

        extractor = TextExtractor(pdf_file, file_type=file_type)

        print("Extractor Initiated...")

        try:
            content = extractor.extract_text()
        except Exception as e:
            print("Error during text extraction: ", e)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while processing the file. Detail: " + str(e),
            )
        
        text_type = extractor.text_type

        print("Text Extracted...")

        master = BotMaster(content=content, content_type=text_type)
        print("Master Initiated...")
        print("Generation Type: ", request.generation_type, ". Generating...")

        # Generation and database insertion logic
        generation_map = {
            "flashcards": (master.generate_flashcards, Flashcard),
            "mcqs": (master.generate_mcqs, MCQ),
            "concepts": (master.generate_concepts, Concept),
            # "qna": (master.generate_qna, QnA),
            "questions": (master.generate_questions, "all"),
            # "fillups": (master.generate_fillups, FillUp)
        }

        if request.generation_type not in generation_map:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid generation type specified.",
            )

        generate_method, model = generation_map[request.generation_type]
        result = generate_method(count=request.count)
        result = master.clean(result)

        for item in result:
            if model != "all":
                db.create(model, **item, deck_id=request.deck_id)

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"message": "File processed successfully!!.", "deck_id": request.deck_id},
        )

    except Exception as e:
        print("Error during file upload: ", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while uploading the file.",
        )
