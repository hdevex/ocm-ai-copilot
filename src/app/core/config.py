import os
from dotenv import load_dotenv

# This function will find and load the variables from the .env file in the project root
load_dotenv()

class Settings:
    """
    Holds all application settings, loaded from environment variables.
    """
    LM_STUDIO_API_URL: str = os.getenv("LM_STUDIO_API_URL")

# Create a single, importable instance of the settings
settings = Settings()