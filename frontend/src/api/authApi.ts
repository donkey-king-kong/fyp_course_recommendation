import type { AuthenticatedUser } from '../types/auth'

// Backend endpoint that verifies the Google ID token and enforces the NTU email domain
const GOOGLE_AUTH_API_URL = 'http://127.0.0.1:8000/auth/google'

export async function loginWithGoogle(credential: string): Promise<AuthenticatedUser> {
  const response = await fetch(GOOGLE_AUTH_API_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ credential }),
  })

  if (!response.ok) {
    // 401, 403 and 503 carry a user-safe detail message from the backend
    let message = 'Google sign-in failed. Please try again.'

    try {
      const body = await response.json()
      if (typeof body.detail === 'string') {
        message = body.detail
      }
    } catch {
      // Keep the generic message when the body is not JSON
    }

    throw new Error(message)
  }

  return response.json()
}
