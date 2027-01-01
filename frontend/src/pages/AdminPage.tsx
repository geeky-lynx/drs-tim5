import {useCallback, useEffect, useState} from 'react'
import {useAuth} from '../auth/context'
import{fetchUsers, deleteUser, fetchAuthorRequests, reviewAuthorRequest, type AdminUser, type AuthorRequest, fetchAdminStats, type AdminStats} from '../api/users'
import{ApiError} from '../api/client'

export function AdminPage(){
    const{token, user} = useAuth()
    const[users, setUsers] = useState<AdminUser[]>([])
    const[requests, setRequests] = useState<AuthorRequest[]>([])
    const[message, setMessage] = useState(``)
    const[busy, setBusy] = useState(false)
    const[stats, setStats] = useState<AdminStats | null>(null)

    const loadData = useCallback(async () =>{
        if(!token) return
        
        try{
            const usersResult = await fetchUsers(token)
            const requestsResult = await fetchAuthorRequests(token)
            const statsResult = await fetchAdminStats(token)

            setUsers(usersResult.users)
            setRequests(requestsResult.requests)
            setStats(statsResult.stats)
        }
        catch(error){
            if(error instanceof ApiError)
            {
                setMessage(error.message)
            }
            else
            {
                setMessage('Greška pri učitavanju!')
            }
        }
    }, [token])

    useEffect(() => {
        void loadData()
    }, [loadData])

    useEffect(() => {
        function refreshAdminData() {
        void loadData()
    }

        window.addEventListener('admin-data-changed', refreshAdminData)

        return () => {
            window.removeEventListener('admin-data-changed', refreshAdminData)
        }
    }, [loadData])

    async function handleDelete(id: number){
        if(!token) return 
        if(!window.confirm('Želiš li da obrišeš korisnika?')) return 

        setBusy(true)
        setMessage('')

        try{
            await deleteUser(id, token)
            setMessage('Korisnik je obrisan.')
            await loadData()
        }
        catch(error){
            if(error instanceof ApiError)
            {
                setMessage(error.message)
            }
            else
            {
                setMessage('Brisanje nije uspelo!')
            }
        }
        finally
        {
            setBusy(false)
        }
    }

    async function handleReview(id: number, decision: 'approve' | 'reject')
    {
        if(!token) return 

        let reason: string | undefined

        if(decision == 'reject')
        {
            const input = window.prompt('Unesi razlog odbijanja: ')
            if(!input?.trim()) return 
            reason = input.trim()

            if(reason.length > 500)
            {
                setMessage('Razlog može imati najviše 500 karaktera!')
                return
            }
        }
        
        setBusy(true)
        setMessage('')

        try
        {
            await reviewAuthorRequest(id, decision, token, reason)
            setMessage('Zahtev je obrađen.')
            await loadData()
        }
        catch(error)
        {
            if(error instanceof ApiError)
            {
                setMessage(error.message)
            }
            else
            {
                setMessage('Obrada zahteva nije uspela.')
            }
        }
        finally 
        {
            setBusy(false)
        }
    }

    return (
    <section className="card">
      <h1>Administracija</h1>

      {message && <p role="status">{message}</p>}

    <h2>Statistika platforme</h2>

        {stats && (
        <div>
            <p>Ukupan broj korisnika: {stats.total_users}</p>
            <p>Broj planinara: {stats.hikers_count}</p>
            <p>Broj autora: {stats.authors_count}</p>
            <p>Broj planinarskih staza: {stats.trail_count}</p>
        </div>
        )}  
      
      <h2>Korisnici</h2>

      {users.map((item) => (
        <div key={item.id}>
          <p>
            <strong>{item.first_name} {item.last_name}</strong>
            {' '}— {item.email} ({item.role})
          </p>

          {item.id !== user?.id && (
            <button
              type="button"
              disabled={busy}
              onClick={() => void handleDelete(item.id)}
            >
              Obriši korisnika
            </button>
          )}
        </div>
      ))}

      <h2>Zahtevi za autora</h2>

      {requests.length === 0 && <p>Nema zahteva.</p>}

      {requests.map((item) => (
        <div key={item.id}>
          <p>
            <strong>{item.first_name} {item.last_name}</strong>
            {' '}— {item.email}
          </p>
          <p>Status: {item.status}</p>

          {item.rejection_reason && <p>Razlog: {item.rejection_reason}</p>}

          {item.status === 'pending' && (<div className="admin-actions">
            <button
                type="button"
                disabled={busy}
                onClick={() => void handleReview(item.id, 'approve')}
                >
                    Odobri
            </button>

            <button
                type="button"
                className="danger"
                disabled={busy}
                onClick={() => void handleReview(item.id, 'reject')}
                >
                    Odbij
            </button>
        </div>
        )}
        </div>
      ))}
    </section>
  )
}
