
from pathlib import Path


# Main project directory
BASE_DIR = Path(__file__).resolve().parent


class Config:

    # Secret key for Flask sessions
    SECRET_KEY = "development-secret-key"

    # Database location
    DATABASE = BASE_DIR / "instance" / "history.sqlite3"

    # Model location
    MODEL_PATH = BASE_DIR / "models" / "intrusion_model.joblib"

    # Maximum upload size: 10 MB
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024
    
    FLOW_IDLE_TIMEOUT = 5
