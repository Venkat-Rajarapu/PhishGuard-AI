import os

from app import create_app
from app.config import DevelopmentConfig, ProductionConfig


# Select application configuration
environment = os.environ.get(
    "APP_ENV",
    "development"
).lower()


if environment == "production":
    config_class = ProductionConfig
else:
    config_class = DevelopmentConfig


# Initialize Flask application
app = create_app(config_class)


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=app.config["DEBUG"]
    )