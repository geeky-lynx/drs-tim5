import { render } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router'
import { vi } from 'vitest'
import type { User } from '../api/types'
import { App } from '../App'
import { AuthProvider } from '../auth/AuthProvider'
import { RequireAuth } from '../auth/RequireAuth'

export const ANA: User = {
  id: 1,
  first_name: 'Ana',
  last_name: 'Anić',
  email: 'ana@example.com',
  birth_date: '2002-05-14',
  gender: 'zenski',
  country: 'Srbija',
  street: 'Glavna',
  street_number: '12a',
  role: 'planinar',
  created_at: '2026-12-20T12:00:00+00:00',
}

type Reply = { status: number; body?: unknown; headers?: Record<string, string> }

export function mockApi(routes: Record<string, Reply | ((init: RequestInit) => Reply)>) {
  const fetchMock = vi.fn(async (url: string, init: RequestInit = {}) => {
    const key = `${init.method ?? 'GET'} ${url}`
    const route = routes[key]
    if (!route) throw new Error(`Neočekivan zahtev: ${key}`)
    const reply = typeof route === 'function' ? route(init) : route
    const body = reply.status === 204 ? null : JSON.stringify(reply.body ?? {})
    return new Response(body, { status: reply.status, headers: reply.headers })
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

export function renderApp(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider>
        <App />
      </AuthProvider>
    </MemoryRouter>,
  )
}

export function renderAdminOnly() {
  return render(
    <MemoryRouter initialEntries={['/admin']}>
      <AuthProvider>
        <Routes>
          <Route element={<RequireAuth roles={['administrator']} />}>
            <Route path="/admin" element={<p>Admin sadržaj</p>} />
          </Route>
          <Route path="/prijava" element={<p>Stranica za prijavu</p>} />
        </Routes>
      </AuthProvider>
    </MemoryRouter>,
  )
}
