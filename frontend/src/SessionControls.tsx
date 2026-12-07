import { useEffect, useState } from 'react'

type Session =
  | { authenticated: false }
  | { authenticated: true; csrfToken: string }

export default function SessionControls() {
  const [session, setSession] = useState<Session | null>(null)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    const controller = new AbortController()

    async function loadSession() {
      try {
        const response = await fetch('/api/session/status/', {
          signal: controller.signal,
        })

        if (!response.ok) {
          throw new Error('Session check failed')
        }

        const data: Session = await response.json()
        setSession(data)
      } catch {
        if (!controller.signal.aborted) {
          setFailed(true)
        }
      }
    }

    void loadSession()
    return () => controller.abort()
  }, [])

  if (failed) {
    return <p role="alert">Couldn’t check your session. Please refresh.</p>
  }

  if (session === null) {
    return <p role="status">Checking session…</p>
  }

  if (!session.authenticated) {
    return <a href="/api/session/login/?next=/">Sign in</a>
  }

  return (
    <form method="post" action="/api/session/sign-out/">
      <input type="hidden" name="csrfmiddlewaretoken" value={session.csrfToken} />
      <button type="submit">Sign out</button>
    </form>
  )
}