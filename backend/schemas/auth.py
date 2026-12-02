from typing import Optional

from pydantic import BaseModel, Field


class GoogleLoginRequest(BaseModel):
    credential: str = Field(
        ...,
        description="Google ID token (JWT) returned by the Google Sign-In button.",
        examples=["eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9..."],
    )


class AuthenticatedUser(BaseModel):
    google_sub: str = Field(..., description="Stable Google account ID (`sub` claim).")
    email: str = Field(..., description="Verified NTU email address.")
    name: Optional[str] = Field(default=None, description="Display name from Google, if shared.")
    given_name: Optional[str] = Field(default=None, description="Given name from Google, if shared.")
    family_name: Optional[str] = Field(default=None, description="Family name from Google, if shared.")
    picture: Optional[str] = Field(default=None, description="Profile picture URL, if shared.")
