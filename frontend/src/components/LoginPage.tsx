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
        givenName: user.given_name ?? '',
        familyName: user.family_name ?? '',
      })
    } catch (loginError) {
      setError(loginError instanceof Error ? loginError.message : 'Google sign-in failed.')
    } finally {
      setIsVerifying(false)
    }
  }

  return (
    <main className="login-shell">
      <section className="login-hero" aria-hidden="true">
        <div className="login-hero-copy">
          <p className="login-brand">NTU Course Recommender</p>
          <p className="login-hero-title">Plan every semester with your degree and career in view.</p>
        </div>
        <RoadmapIllustration />
      </section>

      <section className="login-panel">
        <div className="login-card">
          <h1>Sign in with your NTU email</h1>
          <p className="login-copy">
            Your roadmap, transcript and recommendations stay linked to your account.
          </p>

          {!GOOGLE_CLIENT_ID ? (
            <p className="login-error" role="alert">
              Google sign-in is not configured. Set VITE_GOOGLE_CLIENT_ID in frontend/.env.local.
            </p>
          ) : isVerifying ? (
            <p className="login-status" role="status">Verifying your account</p>
          ) : (
            <div className="login-button">
              <GoogleLogin
                text="signin"
                size="large"
                width="320"
                onSuccess={handleGoogleSuccess}
                onError={() => setError('Google sign-in failed. Please try again.')}
              />
            </div>
          )}

          {error && (
            <p className="login-error" role="alert">
              {error}
            </p>
          )}

          <p className="login-note">Only accounts ending in <strong>@e.ntu.edu.sg</strong> can sign in.</p>
        </div>
      </section>
    </main>
  )
}

// Decorative sketch of the product: semester columns, module nodes and prerequisite lines.
const SEMESTERS = [
  { label: 'Year 1 · Sem 1', modules: [['SC1001', 40], ['SC1005', 120], ['SC1004', 200]] },
  { label: 'Year 1 · Sem 2', modules: [['SC1003', 40], ['SC1007', 120], ['SC1006', 200]] },
  { label: 'Year 2 · Sem 1', modules: [['SC2001', 40], ['SC2002', 120], ['SC2000', 200]] },
] as const

function RoadmapIllustration() {
  return (
    <svg className="login-roadmap" viewBox="0 0 520 300" role="presentation" focusable="false">
      {SEMESTERS.map((semester, column) => {
        const x = 20 + column * 170
        return (
          <g key={semester.label}>
            <text x={x} y="26" className="login-roadmap-label">{semester.label}</text>
            {semester.modules.map(([code, offset]) => {
              const isPick = code === 'SC2002'
              return (
                <g key={code}>
                  <rect x={x} y={offset + 20} width="140" height="52" rx="10" className={isPick ? 'login-node login-node-pick' : 'login-node'} />
                  <text x={x + 14} y={offset + 50} className={isPick ? 'login-node-code login-node-code-pick' : 'login-node-code'}>{code}</text>
                </g>
              )
            })}
          </g>
        )
      })}
      <path d="M160 86 C175 86 175 166 190 166" className="login-link" />
      <path d="M160 166 C175 166 175 246 190 246" className="login-link" />
      <path d="M330 86 C345 86 345 166 360 166" className="login-link" />
      <path d="M330 166 L360 166" className="login-link login-link-pick" />
    </svg>
  )
}

export default LoginPage
