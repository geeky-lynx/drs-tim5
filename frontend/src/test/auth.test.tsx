import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { ANA, mockApi, renderAdminOnly, renderApp } from './helpers'

async function fillLogin(email: string, password: string) {
  const user = userEvent.setup()
  await user.type(screen.getByLabelText('Email'), email)
  await user.type(screen.getByLabelText('Lozinka'), password)
  await user.click(screen.getByRole('button', { name: 'Prijavi se' }))
}

describe('zaštićene stranice', () => {
  it('neprijavljenog korisnika šalju na prijavu', async () => {
    mockApi({})
    renderApp('/')
    expect(await screen.findByRole('heading', { name: 'Prijava' })).toBeInTheDocument()
  })

  it('posle osvežavanja vraćaju korisnika preko sačuvanog tokena', async () => {
    localStorage.setItem('token', 'sacuvan')
    const fetchMock = mockApi({ 'GET /api/auth/me': { status: 200, body: { user: ANA } } })
    renderApp('/')
    expect(await screen.findByRole('heading', { name: 'Zdravo, Ana!' })).toBeInTheDocument()
    const init = fetchMock.mock.calls[0][1] as RequestInit
    expect((init.headers as Record<string, string>).Authorization).toBe('Bearer sacuvan')
  })

  it('istekao token briše sesiju i javlja da je sesija istekla', async () => {
    localStorage.setItem('token', 'istekao')
    mockApi({
      'GET /api/auth/me': {
        status: 401,
        body: { error: { code: 'token_expired', message: 'Sesija je istekla.' } },
      },
    })
    renderApp('/')
    expect(await screen.findByText('Sesija je istekla. Prijavi se ponovo.')).toBeInTheDocument()
    expect(localStorage.getItem('token')).toBeNull()
  })

  it('kad server ne radi, sesija ostaje i može ponovo da se proveri', async () => {
    localStorage.setItem('token', 'sacuvan')
    let serverUp = false
    mockApi({
      'GET /api/auth/me': () =>
        serverUp ? { status: 200, body: { user: ANA } } : { status: 502 },
    })
    renderApp('/')
    expect(await screen.findByRole('heading', { name: 'Server nije dostupan' })).toBeInTheDocument()
    expect(localStorage.getItem('token')).toBe('sacuvan')
    expect(screen.queryByRole('link', { name: 'Prijava' })).not.toBeInTheDocument()

    serverUp = true
    await userEvent.setup().click(screen.getByRole('button', { name: 'Pokušaj ponovo' }))
    expect(await screen.findByRole('heading', { name: 'Zdravo, Ana!' })).toBeInTheDocument()
  })

  it('ni prekinuta mreža ne briše sesiju', async () => {
    localStorage.setItem('token', 'sacuvan')
    const fetchMock = mockApi({})
    fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch'))
    renderApp('/prijava')
    expect(await screen.findByRole('heading', { name: 'Server nije dostupan' })).toBeInTheDocument()
    expect(localStorage.getItem('token')).toBe('sacuvan')
  })

  it('korisnik bez odgovarajuće uloge dobija poruku umesto stranice', async () => {
    localStorage.setItem('token', 't')
    mockApi({ 'GET /api/auth/me': { status: 200, body: { user: ANA } } })
    renderAdminOnly()
    expect(await screen.findByRole('heading', { name: 'Nemaš pristup' })).toBeInTheDocument()
    expect(screen.queryByText('Admin sadržaj')).not.toBeInTheDocument()
  })

  it('administrator vidi administratorsku stranicu', async () => {
    localStorage.setItem('token', 't')
    mockApi({
      'GET /api/auth/me': { status: 200, body: { user: { ...ANA, role: 'administrator' } } },
    })
    renderAdminOnly()
    expect(await screen.findByText('Admin sadržaj')).toBeInTheDocument()
  })
})

describe('prijava', () => {
  it('uspešna prijava čuva token i otvara početnu stranu', async () => {
    const fetchMock = mockApi({
      'POST /api/auth/login': { status: 200, body: { token: 'novi', user: ANA } },
    })
    renderApp('/prijava')
    await fillLogin('ana@example.com', 'planina123')
    expect(await screen.findByRole('heading', { name: 'Zdravo, Ana!' })).toBeInTheDocument()
    expect(localStorage.getItem('token')).toBe('novi')
    const init = fetchMock.mock.calls[0][1] as RequestInit
    expect(JSON.parse(init.body as string)).toEqual({
      email: 'ana@example.com',
      password: 'planina123',
    })
  })

  it('pogrešna lozinka prikazuje poruku sa servera', async () => {
    mockApi({
      'POST /api/auth/login': {
        status: 401,
        body: { error: { code: 'invalid_credentials', message: 'Pogrešan email ili lozinka.' } },
      },
    })
    renderApp('/prijava')
    await fillLogin('ana@example.com', 'pogresna1')
    expect(await screen.findByRole('alert')).toHaveTextContent('Pogrešan email ili lozinka.')
    expect(screen.queryByText('Sesija je istekla. Prijavi se ponovo.')).not.toBeInTheDocument()
  })

  it('zaključan nalog prikazuje koliko minuta treba čekati', async () => {
    mockApi({
      'POST /api/auth/login': {
        status: 429,
        headers: { 'Retry-After': '840' },
        body: { error: { code: 'login_blocked', message: 'Previše pokušaja.' } },
      },
    })
    renderApp('/prijava')
    await fillLogin('ana@example.com', 'pogresna1')
    expect(await screen.findByRole('alert')).toHaveTextContent('Pokušaj ponovo za 14 min.')
  })

  it('ugašen backend iza proxy-ja daje poruku da server nije dostupan', async () => {
    mockApi({ 'POST /api/auth/login': { status: 502 } })
    renderApp('/prijava')
    await fillLogin('ana@example.com', 'planina123')
    expect(await screen.findByRole('alert')).toHaveTextContent('Server nije dostupan.')
  })

  it('nedostupan server daje razumljivu poruku', async () => {
    const fetchMock = mockApi({})
    fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch'))
    renderApp('/prijava')
    await fillLogin('ana@example.com', 'planina123')
    expect(await screen.findByRole('alert')).toHaveTextContent('Server nije dostupan.')
  })
})

describe('registracija', () => {
  async function fillRegistration(overrides: Record<string, string> = {}) {
    const user = userEvent.setup()
    const values: Record<string, string> = {
      Ime: 'Ana',
      Prezime: 'Anić',
      Email: 'ana@example.com',
      Lozinka: 'planina123',
      'Ponovi lozinku': 'planina123',
      'Datum rođenja': '2002-05-14',
      Država: 'Srbija',
      Ulica: 'Glavna',
      Broj: '12a',
      ...overrides,
    }
    for (const [label, value] of Object.entries(values)) {
      if (value) await user.type(screen.getByLabelText(label), value)
    }
    await user.selectOptions(screen.getByLabelText('Pol'), 'zenski')
    await user.click(screen.getByRole('button', { name: 'Registruj se' }))
  }

  it('posle registracije korisnik je odmah prijavljen', async () => {
    const fetchMock = mockApi({
      'POST /api/auth/register': { status: 201, body: { user: ANA } },
      'POST /api/auth/login': { status: 200, body: { token: 'novi', user: ANA } },
    })
    renderApp('/registracija')
    await fillRegistration()
    expect(await screen.findByRole('heading', { name: 'Zdravo, Ana!' })).toBeInTheDocument()
    const sent = JSON.parse((fetchMock.mock.calls[0][1] as RequestInit).body as string)
    expect(sent).toEqual({
      first_name: 'Ana',
      last_name: 'Anić',
      email: 'ana@example.com',
      password: 'planina123',
      birth_date: '2002-05-14',
      gender: 'zenski',
      country: 'Srbija',
      street: 'Glavna',
      street_number: '12a',
    })
    expect(sent).not.toHaveProperty('password_again')
  })

  it('greške sa servera se prikazuju ispod odgovarajućeg polja', async () => {
    mockApi({
      'POST /api/auth/register': {
        status: 409,
        body: {
          error: {
            code: 'email_taken',
            message: 'Nalog sa ovom email adresom već postoji.',
            fields: { email: 'Email adresa je zauzeta.' },
          },
        },
      },
    })
    renderApp('/registracija')
    await fillRegistration()
    expect(await screen.findByText('Email adresa je zauzeta.')).toBeInTheDocument()
    expect(screen.getByLabelText('Email')).toHaveAttribute('aria-invalid', 'true')
    expect(screen.getByRole('alert')).toHaveTextContent('Nalog sa ovom email adresom već postoji.')
  })

  it('lozinke koje se ne poklapaju se ne šalju serveru', async () => {
    const fetchMock = mockApi({})
    renderApp('/registracija')
    await fillRegistration({ 'Ponovi lozinku': 'drugacija123' })
    expect(await screen.findByText('Lozinke se ne poklapaju.')).toBeInTheDocument()
    expect(fetchMock).not.toHaveBeenCalled()
  })
})

describe('odjava', () => {
  it('poništava token na serveru i vraća na prijavu', async () => {
    localStorage.setItem('token', 'aktivan')
    const fetchMock = mockApi({
      'GET /api/auth/me': { status: 200, body: { user: ANA } },
      'POST /api/auth/logout': { status: 204 },
    })
    renderApp('/')
    await userEvent.setup().click(await screen.findByRole('button', { name: 'Odjavi se' }))
    expect(await screen.findByRole('heading', { name: 'Prijava' })).toBeInTheDocument()
    expect(localStorage.getItem('token')).toBeNull()
    const logoutCall = fetchMock.mock.calls.find(([url]) => url === '/api/auth/logout')
    expect(logoutCall).toBeDefined()
    const headers = (logoutCall![1] as RequestInit).headers as Record<string, string>
    expect(headers.Authorization).toBe('Bearer aktivan')
  })

  it('odjavljuje korisnika i kad server nije dostupan', async () => {
    localStorage.setItem('token', 'aktivan')
    const fetchMock = mockApi({ 'GET /api/auth/me': { status: 200, body: { user: ANA } } })
    renderApp('/')
    const button = await screen.findByRole('button', { name: 'Odjavi se' })
    fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch'))
    await userEvent.setup().click(button)
    expect(await screen.findByRole('heading', { name: 'Prijava' })).toBeInTheDocument()
    expect(localStorage.getItem('token')).toBeNull()
  })
})
