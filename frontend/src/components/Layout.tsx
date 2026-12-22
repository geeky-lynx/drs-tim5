import { useState } from 'react'
import { Link, Outlet, useNavigate } from 'react-router'
import { useAuth } from '../auth/context'

import{RealtimeNotifications} from './RealtimeNotifications'

export function Layout() {
  const { user, unreachable, logout } = useAuth()
  const navigate = useNavigate()
  const [leaving, setLeaving] = useState(false)

  async function handleLogout() {
    setLeaving(true)
    await logout()
    setLeaving(false)
    navigate('/prijava', { replace: true })
  }

  return (
    <>
      <header className="topbar">
        <Link to="/" className="brand">
          Planinarske staze
        </Link>
        <nav>
          {user ? (
            <>
              <span className="who">
                {user.first_name} {user.last_name}
              </span>
              <Link to="/profil">Moj profil</Link>
              {user.role == 'administrator' && (<Link to="/admin">Administracija</Link>)}
              
              <button type="button" className="secondary" onClick={handleLogout} disabled={leaving}>
                Odjavi se
              </button>
            </>
          ) : unreachable ? null : (
            <>
              <Link to="/prijava">Prijava</Link>
              <Link to="/registracija">Registracija</Link>
            </>
          )}
        </nav>
      </header>
      <main>
        {user && <RealtimeNotifications key={user.id} />}
        <Outlet />
      </main>
    </>
  )
}
