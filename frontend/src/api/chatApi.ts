import type { ChatRequest, ChatResponse } from '../types/chat'

const CHAT_API_URL = 'http://127.0.0.1:8000/chat'
const CHAT_TIMEOUT_MS = 30000 // longer than the backend's 20 s model timeout, so its fallback can arrive

export async function sendChatMessage(request: ChatRequest): Promise<ChatResponse> {
  const controller = new AbortController()
  const timeoutId = window.setTimeout(() => controller.abort(), CHAT_TIMEOUT_MS)

  try {
    const response = await fetch(CHAT_API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
      signal: controller.signal,
    })

    if (!response.ok) {
      throw new Error('Failed to send chat message')
    }

    return response.json() as Promise<ChatResponse>
  } finally {
    window.clearTimeout(timeoutId)
  }
}
