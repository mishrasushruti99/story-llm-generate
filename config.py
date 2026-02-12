# config.py
import os
from dotenv import load_dotenv
from dataclasses import dataclass
from typing import Optional

load_dotenv()

@dataclass
class GCPConfig:
    """GCP-specific configuration"""
    project_id: str
    location: str
    model_name: str
    credentials_path: Optional[str] = None
    
    @classmethod
    def from_env(cls):
        """Load configuration from environment variables"""
        return cls(
            project_id=os.environ.get("GCP_PROJECT_ID", "XXXXXXXX"),
            location=os.environ.get("GCP_LOCATION", "us-central1"),
            model_name=os.environ.get("GCP_MODEL", "gemini-2.0-flash-lite-001"),
            credentials_path=os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
        )
    
    def validate(self):
        """Validate that required configuration is present"""
        if not self.project_id:
            raise ValueError("GCP_PROJECT_ID environment variable is required")
        if not self.credentials_path:
            raise ValueError("GOOGLE_APPLICATION_CREDENTIALS environment variable is required")
        if not os.path.exists(self.credentials_path):
            raise ValueError(f"Credentials file not found: {self.credentials_path}")


@dataclass
class StoryConfig:
    """Story generation configuration"""
    max_tokens: int = 1024
    temperature: float = 0.9
    top_p: float = 0.95
    max_conversation_history: int = 20  # Limit history to prevent token overflow
    
    # Story-specific settings
    scene_length_min: int = 200
    scene_length_max: int = 400
    choices_per_scene_min: int = 2
    choices_per_scene_max: int = 4
    
    @classmethod
    def from_env(cls):
        """Load story configuration from environment"""
        return cls(
            max_tokens=int(os.environ.get("STORY_MAX_TOKENS", "1024")),
            temperature=float(os.environ.get("STORY_TEMPERATURE", "0.9")),
            top_p=float(os.environ.get("STORY_TOP_P", "0.95")),
        )


@dataclass
class AppConfig:
    """Application-wide configuration"""
    saves_directory: str = "saves"
    auto_save_interval: int = 5  # Auto-save every N choices
    enable_logging: bool = True
    log_file: str = "story_app.log"
    
    @classmethod
    def from_env(cls):
        """Load app configuration from environment"""
        return cls(
            saves_directory=os.environ.get("SAVES_DIR", "saves"),
            auto_save_interval=int(os.environ.get("AUTO_SAVE_INTERVAL", "5")),
            enable_logging=os.environ.get("ENABLE_LOGGING", "true").lower() == "true",
            log_file=os.environ.get("LOG_FILE", "story_app.log")
        )


class Config:
    """Main configuration class combining all configs"""
    def __init__(self):
        self.gcp = GCPConfig.from_env()
        self.story = StoryConfig.from_env()
        self.app = AppConfig.from_env()
    
    def validate(self):
        """Validate all configurations"""
        self.gcp.validate()
        
        # Create saves directory if it doesn't exist
        os.makedirs(self.app.saves_directory, exist_ok=True)


# Available story genres
GENRES = [
    "fantasy",
    "scifi",
    "mystery",
    "horror",
    "romance",
    "thriller",
    "western",
    "noir",
    "adventure"
]

# Character trait options
CHARACTER_TRAITS = [
    "brave",
    "cunning",
    "compassionate",
    "ruthless",
    "wise",
    "impulsive",
    "loyal",
    "ambitious",
    "mysterious",
    "charismatic"
]

# Story tone options
STORY_TONES = [
    "dark",
    "lighthearted",
    "serious",
    "comedic",
    "mysterious",
    "epic",
    "intimate",
    "action-packed"
]