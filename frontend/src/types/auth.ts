// Mirrors the backend AuthenticatedUser schema (snake_case, like the other API types).
export interface AuthenticatedUser {
  google_sub: string
  email: string
  name: string | null
  picture: string | null
}
