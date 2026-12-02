import os
from typing import Optional

from dotenv import load_dotenv
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from backend.schemas.auth import AuthenticatedUser

load_dotenv()

ALLOWED_EMAIL_DOMAIN = "@e.ntu.edu.sg"


class AuthConfigError(Exception):
    """The server has no GOOGLE_CLIENT_ID configured."""


class InvalidGoogleTokenError(Exception):
    """The Google token is invalid, expired, or issued for another client."""


class NonNtuAccountError(Exception):
    """The Google account is not a verified @e.ntu.edu.sg address."""


# Read lazily so the rest of the app still starts without Google configured.
def get_google_client_id() -> Optional[str]:
    return os.getenv("GOOGLE_CLIENT_ID") or None


# Checks signature, audience, expiry and issuer through google-auth.
def verify_google_credential(credential: str) -> dict:
    client_id = get_google_client_id()
    if not client_id:
        raise AuthConfigError("GOOGLE_CLIENT_ID is not configured")

    try:
        return id_token.verify_oauth2_token(credential, google_requests.Request(), client_id)
    except ValueError as error:
        raise InvalidGoogleTokenError(str(error)) from error


# The leading "@" is part of the suffix so lookalike domains fail.
def is_allowed_ntu_email(email: str, email_verified: object) -> bool:
    if email_verified is not True:
        return False

    return email.strip().lower().endswith(ALLOWED_EMAIL_DOMAIN)


def authenticate_google_user(credential: str) -> AuthenticatedUser:
    claims = verify_google_credential(credential)
    email = str(claims.get("email", "")).strip().lower()

    if not is_allowed_ntu_email(email, claims.get("email_verified")):
        raise NonNtuAccountError("Not a verified NTU email")

    return AuthenticatedUser(
        google_sub=claims["sub"],
        email=email,
        name=claims.get("name"),
        given_name=claims.get("given_name"),
        family_name=claims.get("family_name"),
        picture=claims.get("picture"),
    )
