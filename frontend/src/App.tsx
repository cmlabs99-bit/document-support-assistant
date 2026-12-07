import { useState } from 'react'
import type { FormEvent } from 'react'
import SessionControls from './SessionControls'

type AnswerResponse = {
  status: string
  answer?: string
  source_slug?: string
  sources?: { slug: string; title: string }[]
}

function App() {
  const [question, setQuestion] = useState('')
  const [pending, setPending] = useState(false)
  const [message, setMessage] = useState('')
  const [source, setSource] = useState('')

  async function ask(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!question.trim()) return

    const csrfToken = document.cookie
      .split('; ')
      .find((cookie) => cookie.startsWith('csrftoken='))
      ?.slice('csrftoken='.length)

    setSource('')
    if (!csrfToken) {
      setMessage('Sign in before asking a question.')
      return
    }

    setPending(true)
    setMessage('Searching support documents…')

    try {
      const response = await fetch('/api/ask/', {
        method: 'POST',
        credentials: 'same-origin',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken,
        },
        body: JSON.stringify({
          question: question.trim(),
          search_mode: 'hybrid',
          generate_answer: true,
        }),
      })

      if (response.status === 401 || response.status === 403) {
        setMessage('Sign in again and retry.')
        return
      }

      const result: AnswerResponse = await response.json()
      if (!response.ok) {
        setMessage('The assistant is temporarily unavailable. Try again.')
        return
      }

      setMessage(result.answer ?? 'I couldn’t find an answer in the support documents.')
      setSource(
        result.sources?.find((item) => item.slug === result.source_slug)?.title ?? '',
      )
    } catch {
      setMessage('Couldn’t reach the assistant. Check that Django is running.')
    } finally {
      setPending(false)
    }
  }

  return (
    <main>
      <h1>Document Support Assistant</h1>
      <SessionControls />

      <form onSubmit={ask}>
        <label htmlFor="question">Your question</label>
        <input
          id="question"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          maxLength={500}
          required
        />
        <button type="submit" disabled={pending}>Ask</button>
      </form>

      <p role="status">{message}</p>
      {source && <p>Source: {source}</p>}
    </main>
  )
}

export default App