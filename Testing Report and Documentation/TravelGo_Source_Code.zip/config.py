"""Application configuration for TravelGo."""

import os
from datetime import timedelta


class Config:
    """Base configuration loaded from environment variables."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "travelgo-dev-secret-change-in-production")

    # Secure session cookie defaults
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "false").lower() == "true"
    PERMANENT_SESSION_LIFETIME = timedelta(hours=12)

    # AWS / boto3 configuration
    AWS_REGION = os.environ.get("AWS_REGION", "ap-southeast-2")
    DYNAMODB_USERS_TABLE = os.environ.get("DYNAMODB_USERS_TABLE", "TravelGousers")
    DYNAMODB_BOOKINGS_TABLE = os.environ.get("DYNAMODB_BOOKINGS_TABLE", "TravelGoBookings")
    SNS_TOPIC_ARN = os.environ.get(
        "SNS_TOPIC_ARN",
        "arn:aws:sns:ap-southeast-2:060668531458:TravelGoBookingAlerts",
    )

    # Storage mode: "auto" (try boto3 DynamoDB, fallback to local JSON if unconfigured),
    # "aws" (strict boto3 DynamoDB), or "local" (local JSON file for offline dev/testing)
    TRAVELGO_STORAGE = os.environ.get("TRAVELGO_STORAGE", "auto").lower()
    LOCAL_STORE_PATH = os.environ.get(
        "LOCAL_STORE_PATH",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "local_store.json"),
    )
