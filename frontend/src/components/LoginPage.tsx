import { useState } from 'react'
import { GoogleLogin } from '@react-oauth/google'
import type { CredentialResponse } from '@react-oauth/google'
import { loginWithGoogle } from '../api/authApi'
import { useProfileStore } from '../store/useProfileStore'
import './LoginPage.css'

const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID

function LoginPage() {
  // Activate an existing browser-saved profile, or create one for this Google account.
  const loginWithGoogleAccount = useProfileStore((state) => state.loginWithGoogleAccount)

  const [isVerifying, setIsVerifying] = useState(false)
  const [error, setError] = useState('')

  // The backend verifies the token and enforces the @e.ntu.edu.sg rule.
  async function handleGoogleSuccess(credentialResponse: CredentialResponse) {
    if (!credentialResponse.credential) {
      setError('Google did not return a sign-in token. Please try again.')
      return
    }

    setError('')
    setIsVerifying(true)

    try {
      const user = await loginWithGoogle(credentialResponse.credential)
      loginWithGoogleAccount({
        googleSub: user.google_sub,
        email: user.email,
        name: user.name ?? '',
      })
    } catch (loginError) {
      setError(loginError instanceof Error ? loginError.message : 'Google sign-in failed.')
    } finally {
      setIsVerifying(false)
    }
  }

  return (
    <main className="login-shell">
      <section className="login-card">
        <p className="login-eyebrow">NTU Course Recommender</p>
        <h1>Sign in with your NTU email</h1>
        <p className="login-copy">
          Sign in with a Google account registered to your NTU email (@e.ntu.edu.sg).
          This identifies your profile and keeps your roadmap progress available.
        </p>

        {!GOOGLE_CLIENT_ID ? (
          <p className="login-error" role="alert">
            Google sign-in is not configured. Set VITE_GOOGLE_CLIENT_ID in frontend/.env.local.
          </p>
        ) : isVerifying ? (
          <p className="login-copy">Verifying your account...</p>
        ) : (
          <GoogleLogin
            onSuccess={handleGoogleSuccess}
            onError={() => setError('Google sign-in failed. Please try again.')}
          />
        )}

        {error && (
          <p className="login-error" role="alert">
            {error}
          </p>
        )}
      </section>
    </main>
  )
}

export default LoginPage
