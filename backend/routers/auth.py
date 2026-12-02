from fastapi import APIRouter, HTTPException

from backend.schemas.auth import AuthenticatedUser, GoogleLoginRequest
from backend.services.auth_service import (
    AuthConfigError,
    InvalidGoogleTokenError,
    NonNtuAccountError,
    authenticate_google_user,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/google",
    response_model=AuthenticatedUser,
    summary="Sign in with a Google account registered to an NTU email",
    description=(
        "Verifies a Google ID token and accepts only accounts whose verified "
        "email ends with `@e.ntu.edu.sg`. No server session is created yet."
    ),
    responses={
        200: {"description": "Verified NTU account."},
        401: {"description": "Token invalid, expired, or issued for a different client ID."},
        403: {"description": "Email is not verified or is not an @e.ntu.edu.sg address."},
        422: {"description": "Missing or malformed request body."},
        503: {"description": "GOOGLE_CLIENT_ID is not configured on the server."},
    },
)
def login_with_google(request: GoogleLoginRequest) -> AuthenticatedUser:
    try:
        return authenticate_google_user(request.credential)
    except AuthConfigError:
        raise HTTPException(status_code=503, detail="Google sign-in is not configured on the server.")
    except InvalidGoogleTokenError:
        raise HTTPException(status_code=401, detail="Google sign-in failed. Please try again.")
    except NonNtuAccountError:
        raise HTTPException(
            status_code=403,
            detail="Please sign in with a Google account registered to your NTU email (@e.ntu.edu.sg).",
        )
