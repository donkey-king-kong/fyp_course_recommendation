import { create } from 'zustand'
import { sendChatMessage } from '../api/chatApi'
import type { ChatCourseContext, ChatMessage } from '../types/chat'

interface ChatState {
  isOpen: boolean
  messages: ChatMessage[]
  isSending: boolean
  open: () => void
  close: () => void
  toggle: () => void
  sendMessage: (text: string, courseContext?: ChatCourseContext) => Promise<void>
  askAboutCourse: (courseContext: ChatCourseContext) => Promise<void>
}

let nextMessageId = 1

// Chat is intentionally not persisted: it is lost on reload, which is fine for the stub.
export const useChatStore = create<ChatState>()((set, get) => ({
  isOpen: false,
  messages: [],
  isSending: false,

  open: () => set({ isOpen: true }),
  close: () => set({ isOpen: false }),
  toggle: () => set((state) => ({ isOpen: !state.isOpen })),

  sendMessage: async (text, courseContext) => {
    const message = text.trim()

    if (!message || get().isSending) {
      return
    }

    set((state) => ({
      isSending: true,
      messages: [...state.messages, { id: nextMessageId++, role: 'student', text: message }],
    }))

    try {
      const response = await sendChatMessage({ message, courseContext: courseContext ?? null })
      set((state) => ({
        messages: [...state.messages, { id: nextMessageId++, role: 'assistant', text: response.reply }],
      }))
    } catch {
      set((state) => ({
        messages: [
          ...state.messages,
          {
            id: nextMessageId++,
            role: 'assistant',
            text: 'Could not reach the assistant. Make sure the backend is running.',
            isError: true,
          },
        ],
      }))
    } finally {
      set({ isSending: false })
    }
  },

  askAboutCourse: async (courseContext) => {
    set({ isOpen: true })
    await get().sendMessage(`Why is ${courseContext.courseCode} recommended for me?`, courseContext)
  },
}))
