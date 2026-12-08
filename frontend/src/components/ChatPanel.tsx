import { useEffect, useRef, useState } from 'react'
import type { KeyboardEvent } from 'react'
import { useChatStore } from '../store/useChatStore'
import ClassicLoader from './ClassicLoader'
import './ChatPanel.css'

const MAX_MESSAGE_LENGTH = 500

// Splits a reply into paragraphs and "- " bullet lists so facts read as separate points.
function ChatMessageText({ text }: { text: string }) {
  const lines = text.split('\n')
  const blocks: Array<{ type: 'text' | 'list'; lines: string[] }> = []

  lines.forEach((line) => {
    const isBullet = line.startsWith('- ')
    const type = isBullet ? 'list' : 'text'
    const lastBlock = blocks[blocks.length - 1]
    const content = isBullet ? line.slice(2) : line

    if (lastBlock && lastBlock.type === type) {
      lastBlock.lines.push(content)
    } else {
      blocks.push({ type, lines: [content] })
    }
  })

  return (
    <>
      {blocks.map((block, blockIndex) =>
        block.type === 'list' ? (
          <ul key={blockIndex}>
            {block.lines.map((line, lineIndex) => (
              <li key={lineIndex}>{line}</li>
            ))}
          </ul>
        ) : (
          <p key={blockIndex}>{block.lines.join(' ')}</p>
        ),
      )}
    </>
  )
}

// Right-side drawer for the chat stub. The student can close it with the button or Esc.
export default function ChatPanel() {
  const isOpen = useChatStore((state) => state.isOpen)
  const messages = useChatStore((state) => state.messages)
  const isSending = useChatStore((state) => state.isSending)
  const close = useChatStore((state) => state.close)
  const sendMessage = useChatStore((state) => state.sendMessage)
  const [draft, setDraft] = useState('')
  const inputRef = useRef<HTMLTextAreaElement>(null)
  const listEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (isOpen) {
      inputRef.current?.focus()
    }
  }, [isOpen])

  useEffect(() => {
    listEndRef.current?.scrollIntoView?.({ block: 'end' })
  }, [messages, isSending])

  useEffect(() => {
    if (!isOpen) {
      return
    }

    function handleKeyDown(event: globalThis.KeyboardEvent) {
      if (event.key === 'Escape') {
        close()
      }
    }

    window.addEventListener('keydown', handleKeyDown)

    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [isOpen, close])

  function submitDraft() {
    const text = draft.trim()

    if (!text || isSending) {
      return
    }

    setDraft('')
    void sendMessage(text)
  }

  // Enter sends; Shift+Enter keeps the default new line.
  function handleInputKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      submitDraft()
    }
  }

  if (!isOpen) {
    return null
  }

  return (
    <aside className="chat-panel" role="complementary" aria-label="Course chat">
      <div className="chat-panel-header">
        <h2>Ask about your courses</h2>
        <button type="button" onClick={close} aria-label="Close chat">
          ×
        </button>
      </div>
      <div className="chat-panel-messages" role="log" aria-live="polite" aria-label="Chat messages">
        {messages.length === 0 && (
          <p className="chat-panel-empty">
            Open a recommended course and press "Why is this recommended?" to see the reasons here.
          </p>
        )}
        {messages.map((message) => (
          <div
            key={message.id}
            className={[
              'chat-message',
              `chat-message-${message.role}`,
              message.isError ? 'chat-message-error' : '',
            ].filter(Boolean).join(' ')}
          >
            <ChatMessageText text={message.text} />
            {message.replySource === 'model' && (
              <p className="chat-message-note">
                AI-written from your recommendation facts. Check important details with official NTU sources.
              </p>
            )}
          </div>
        ))}
        {isSending && (
          <p className="chat-panel-loading">
            <ClassicLoader className="chat-panel-loader" />
            Thinking...
          </p>
        )}
        <div ref={listEndRef} />
      </div>
      <form
        className="chat-panel-form"
        onSubmit={(event) => {
          event.preventDefault()
          submitDraft()
        }}
      >
        <textarea
          ref={inputRef}
          value={draft}
          rows={2}
          maxLength={MAX_MESSAGE_LENGTH}
          aria-label="Chat message"
          placeholder="Type a message"
          onChange={(event) => setDraft(event.target.value)}
          onKeyDown={handleInputKeyDown}
        />
        <button type="submit" disabled={isSending || draft.trim().length === 0} aria-label="Send message">
          Send
        </button>
      </form>
      <p className="chat-panel-privacy">
        Messages are sent to an external AI service (DeepSeek). Don't include personal details.
      </p>
    </aside>
  )
}
