from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import endpoints

# Initialize the main FastAPI application instance.
# Providing metadata like title and version is great for auto-generated documentation.
app = FastAPI(
    title="OCM AI Co-Pilot API",
    description="The AI core service for the OCM ecosystem.",
    version="0.1.0"
)

# Add CORS middleware to allow frontend access from different port
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Allow React app
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the API router. All routes defined in endpoints.py will be available under /api/v1.
# Using tags helps organize the endpoints in the Swagger UI.
app.include_router(endpoints.router, prefix="/api/v1", tags=["AI Services"])

@app.get("/", include_in_schema=False)
def read_root():
    """A simple root endpoint to confirm the app is running."""
    return {"message": "Welcome to the OCM AI Co-Pilot API. Visit /docs for the API documentation."}