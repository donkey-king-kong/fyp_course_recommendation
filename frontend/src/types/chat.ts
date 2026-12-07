import type { RecommendationMarketDetail } from './recommendation'

export interface ChatExplanationFact {
  kind: string
  text: string
}

// The recommended course the student is asking about. Holds no personal data.
export interface ChatCourseContext {
  courseCode: string
  title: string
  careerGoal: string
  recommendationSource: 'career' | 'interest'
  explanationFacts: ChatExplanationFact[]
  marketDetail: RecommendationMarketDetail | null
}

export interface ChatRequest {
  message: string
  courseContext: ChatCourseContext | null
}

export interface ChatResponse {
  reply: string
  replySource: 'template'
}

export interface ChatMessage {
  id: number
  role: 'student' | 'assistant'
  text: string
  isError?: boolean
}
