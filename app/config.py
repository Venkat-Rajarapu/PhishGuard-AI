import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

INSTANCE_DIR = PROJECT_ROOT / "instance"


class Config:

    SECRET_KEY = os.environ.get("SECRET_KEY")

    DATABASE = str(
        INSTANCE_DIR / "phishing_detection.db"
    )

    DEBUG = False

    TESTING = False


class DevelopmentConfig(Config):

    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "dev-only-secret-key-change-before-deployment"
    )

    DEBUG = True


class ProductionConfig(Config):

    DEBUG = False


class TestingConfig(DevelopmentConfig):
    
    DEBUG = False

    TESTING = True

    DATABASE = str(
        INSTANCE_DIR / "phishing_detection_test.db"
    )