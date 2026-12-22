import { useState, type ChangeEvent, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router'
import { ApiError } from '../api/client'
import type { FieldErrors, RegisterData } from '../api/types'
import { useAuth } from '../auth/context'
import { Field } from '../components/Field'

const EMPTY: RegisterData = {
  first_name: '',
  last_name: '',
  email: '',
  password: '',
  birth_date: '',
  gender: '',
  country: '',
  street: '',
  street_number: '',
}

const REQUIRED = 'Polje je obavezno.'

function checkLocally(data: RegisterData, passwordAgain: string): FieldErrors {
  const errors: FieldErrors = {}
  for (const [key, value] of Object.entries(data)) {
    if (!value.trim()) errors[key] = REQUIRED
  }
  if (data.password && data.password.length < 8) errors.password = 'Najmanje 8 karaktera.'
  if (!passwordAgain) errors.password_again = REQUIRED
  else if (passwordAgain !== data.password) errors.password_again = 'Lozinke se ne poklapaju.'
  return errors
}

export function RegisterPage() {
  const { register } = useAuth()
  const navigate = useNavigate()
  const [data, setData] = useState<RegisterData>(EMPTY)
  const [passwordAgain, setPasswordAgain] = useState('')
  const [fields, setFields] = useState<FieldErrors>({})
  const [message, setMessage] = useState<string | null>(null)
  const [sending, setSending] = useState(false)

  function update(event: ChangeEvent<HTMLInputElement | HTMLSelectElement>) {
    const { name, value } = event.target
    setData((current) => ({ ...current, [name]: value }))
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setMessage(null)
    const localErrors = checkLocally(data, passwordAgain)
    setFields(localErrors)
    if (Object.keys(localErrors).length > 0) {
      setMessage('Podaci nisu ispravni.')
      return
    }

    setSending(true)
    try {
      await register(data)
      navigate('/', { replace: true })
    } catch (error) {
      if (error instanceof ApiError) {
        setMessage(error.message)
        setFields(error.fields)
      } else {
        setMessage('Došlo je do greške. Pokušaj ponovo.')
      }
    } finally {
      setSending(false)
    }
  }

  const text = (name: keyof RegisterData, label: string, autoComplete?: string) => (
    <Field
      label={label}
      name={name}
      value={data[name]}
      onChange={update}
      error={fields[name]}
      autoComplete={autoComplete}
      required
    />
  )

  return (
    <section className="card">
      <h1>Registracija</h1>
      {message && (
        <p className="alert" role="alert">
          {message}
        </p>
      )}
      <form onSubmit={handleSubmit} noValidate>
        <div className="grid">
          {text('first_name', 'Ime', 'given-name')}
          {text('last_name', 'Prezime', 'family-name')}
        </div>
        <Field
          label="Email"
          name="email"
          type="email"
          autoComplete="email"
          value={data.email}
          onChange={update}
          error={fields.email}
          required
        />
        <div className="grid">
          <Field
            label="Lozinka"
            name="password"
            type="password"
            autoComplete="new-password"
            value={data.password}
            onChange={update}
            error={fields.password}
            required
          />
          <Field
            label="Ponovi lozinku"
            name="password_again"
            type="password"
            autoComplete="new-password"
            value={passwordAgain}
            onChange={(event) => setPasswordAgain(event.target.value)}
            error={fields.password_again}
            required
          />
        </div>
        <div className="grid">
          <Field
            label="Datum rođenja"
            name="birth_date"
            type="date"
            value={data.birth_date}
            onChange={update}
            error={fields.birth_date}
            required
          />
          <Field label="Pol" name="gender" error={fields.gender}>
            <select
              id="gender"
              name="gender"
              value={data.gender}
              onChange={update}
              aria-invalid={fields.gender ? true : undefined}
              aria-describedby={fields.gender ? 'gender-error' : undefined}
              required
            >
              <option value="">Izaberi…</option>
              <option value="muski">Muški</option>
              <option value="zenski">Ženski</option>
              <option value="drugo">Drugo</option>
            </select>
          </Field>
        </div>
        {text('country', 'Država', 'country-name')}
        <div className="grid street">
          {text('street', 'Ulica', 'address-line1')}
          {text('street_number', 'Broj')}
        </div>
        <button type="submit" disabled={sending}>
          {sending ? 'Slanje…' : 'Registruj se'}
        </button>
      </form>
      <p className="muted">
        Već imaš nalog? <Link to="/prijava">Prijavi se</Link>
      </p>
    </section>
  )
}
