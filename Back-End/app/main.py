from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints import users, auth, decks, tools, upload, improvements, progress
from app.db.db_init import create_tables

create_tables()

# Initialize the app
app = FastAPI(
    title="FastAPI Backend",
    description="A scalable and robust FastAPI backend with security checks.",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Replace with specific domains in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(decks.router, prefix="/api/v1/decks", tags=["Decks"])
app.include_router(tools.router, prefix="/api/v1/tools")
app.include_router(improvements.router, prefix="/api/v1/improvements", tags=["Improvements"])
app.include_router(progress.router, prefix="/api/v1/progress", tags=["Progress"])
app.include_router(upload.router, prefix="/api/v1/upload", tags=["Upload"])

# Root endpoint
@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Welcome to the MindMastery backend!"}
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
