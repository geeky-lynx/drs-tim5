import { Navigate, Outlet, useLocation } from 'react-router'
import type { Role } from '../api/types'
import { useAuth } from './context'

function ServerUnavailable() {
  const { retry, checking } = useAuth()
  return (
    <section className="card narrow">
      <h1>Server nije dostupan</h1>
      <p>Ne možemo da proverimo tvoju prijavu. Ostaješ prijavljen, pokušaj ponovo za koji trenutak.</p>
      <button type="button" onClick={() => void retry()} disabled={checking}>
        {checking ? 'Proveravam…' : 'Pokušaj ponovo'}
      </button>
    </section>
  )
}

export function RequireAuth({ roles }: { roles?: Role[] }) {
  const { user, checking, unreachable } = useAuth()
  const location = useLocation()

  if (unreachable && !user) return <ServerUnavailable />

  if (checking) return <p className="status">Učitavanje…</p>

  if (!user) return <Navigate to="/prijava" replace state={{ from: location.pathname }} />

  if (roles && !roles.includes(user.role)) {
    return (
      <section className="card">
        <h1>Nemaš pristup</h1>
        <p>Ova stranica nije dostupna za tvoju ulogu.</p>
      </section>
    )
  }

  return <Outlet />
}

export function GuestOnly() {
  const { user, checking, unreachable } = useAuth()
  if (unreachable && !user) return <ServerUnavailable />
  if (checking) return <p className="status">Učitavanje…</p>
  if (user) return <Navigate to="/" replace />
  return <Outlet />
}
