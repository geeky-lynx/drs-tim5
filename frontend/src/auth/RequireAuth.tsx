import { Navigate, Outlet, useLocation } from 'react-router'
import type { Role } from '../api/types'
import { useAuth } from './context'

export function RequireAuth({ roles }: { roles?: Role[] }) {
  const { user, checking } = useAuth()
  const location = useLocation()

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
  const { user, checking } = useAuth()
  if (checking) return <p className="status">Učitavanje…</p>
  if (user) return <Navigate to="/" replace />
  return <Outlet />
}
