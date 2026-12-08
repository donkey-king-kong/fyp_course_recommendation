import { create } from 'zustand'
import { sendChatMessage } from '../api/chatApi'
import type { ChatCourseContext, ChatMessage } from '../types/chat'

interface ChatState {
  isOpen: boolean
  messages: ChatMessage[]
  isSending: boolean
  activeCourseContext: ChatCourseContext | null
  open: () => void
  close: () => void
  toggle: () => void
  sendMessage: (text: string, courseContext?: ChatCourseContext) => Promise<void>
  askAboutCourse: (courseContext: ChatCourseContext) => Promise<void>
}

let nextMessageId = 1
const MAX_HISTORY = 6
const MAX_HISTORY_TEXT = 2000 // matches the backend limit

// Chat is intentionally not persisted: it is lost on reload, which is fine for the stub.
export const useChatStore = create<ChatState>()((set, get) => ({
  isOpen: false,
  messages: [],
  isSending: false,
  activeCourseContext: null,

  open: () => set({ isOpen: true }),
  close: () => set({ isOpen: false }),
  toggle: () => set((state) => ({ isOpen: !state.isOpen })),

  sendMessage: async (text, courseContext) => {
    const message = text.trim()

    if (!message || get().isSending) {
      return
    }

    // Follow-ups reuse the last course the student asked about. History is taken before this
    // message is added, and error messages are skipped.
    const activeContext = courseContext ?? get().activeCourseContext
    const history = get()
      .messages.filter((item) => !item.isError)
      .slice(-MAX_HISTORY)
      .map((item) => ({ role: item.role, text: item.text.slice(0, MAX_HISTORY_TEXT) }))

    set((state) => ({
      activeCourseContext: activeContext,
      isSending: true,
      messages: [...state.messages, { id: nextMessageId++, role: 'student', text: message }],
    }))

    try {
      const response = await sendChatMessage({ message, courseContext: activeContext, history })
      set((state) => ({
        messages: [...state.messages, { id: nextMessageId++, role: 'assistant', text: response.reply, replySource: response.replySource }],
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
