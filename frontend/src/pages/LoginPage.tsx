import { useState, type FormEvent } from 'react'
import { Link, useLocation, useNavigate } from 'react-router'
import { ApiError } from '../api/client'
import type { FieldErrors } from '../api/types'
import { useAuth } from '../auth/context'
import { Field } from '../components/Field'

function blockedMessage(seconds: number | null): string {
  if (!seconds) return 'Nalog je privremeno zaključan zbog više neuspešnih pokušaja.'
  const minutes = Math.ceil(seconds / 60)
  return `Nalog je privremeno zaključan zbog više neuspešnih pokušaja. Pokušaj ponovo za ${minutes} min.`
}

export function LoginPage() {
  const { login, sessionExpired } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [message, setMessage] = useState<string | null>(null)
  const [fields, setFields] = useState<FieldErrors>({})
  const [sending, setSending] = useState(false)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setSending(true)
    setMessage(null)
    setFields({})
    try {
      await login(email.trim(), password)
      const from = (location.state as { from?: string } | null)?.from
      navigate(from ?? '/', { replace: true })
    } catch (error) {
      if (error instanceof ApiError) {
        setMessage(error.status === 429 ? blockedMessage(error.retryAfter) : error.message)
        setFields(error.fields)
      } else {
        setMessage('Došlo je do greške. Pokušaj ponovo.')
      }
    } finally {
      setSending(false)
    }
  }

  return (
    <section className="card narrow">
      <h1>Prijava</h1>
      {sessionExpired && !message && (
        <p className="notice">Sesija je istekla. Prijavi se ponovo.</p>
      )}
      {message && (
        <p className="alert" role="alert">
          {message}
        </p>
      )}
      <form onSubmit={handleSubmit} noValidate>
        <Field
          label="Email"
          name="email"
          type="email"
          autoComplete="email"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
          error={fields.email}
          required
        />
        <Field
          label="Lozinka"
          name="password"
          type="password"
          autoComplete="current-password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          error={fields.password}
          required
        />
        <button type="submit" disabled={sending}>
          {sending ? 'Prijavljivanje…' : 'Prijavi se'}
        </button>
      </form>
      <p className="muted">
        Nemaš nalog? <Link to="/registracija">Registruj se</Link>
      </p>
    </section>
  )
}
