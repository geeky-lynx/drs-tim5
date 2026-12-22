import {useCallback, useEffect, useState} from 'react'
import {useAuth} from '../auth/context'
import{fetchUsers, deleteUser, fetchAuthorRequests, reviewAuthorRequest, type AdminUser, type AuthorRequest} from '../api/users'
import{ApiError} from '../api/client'

export function AdminPage(){
    const{token, user} = useAuth()
    const[users, setUsers] = useState<AdminUser[]>([])
    const[requests, setRequests] = useState<AuthorRequest[]>([])
    const[message, setMessage] = useState(``)
    const[busy, setBusy] = useState(false)

    const loadData = useCallback(async () =>{
        if(!token) return
        
        try{
            const usersResult = await fetchUsers(token)
            const requestsResult = await fetchAuthorRequests(token)

            setUsers(usersResult.users)
            setRequests(requestsResult.requests)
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
        if(!token) return

        Promise.all([fetchUsers(token), fetchAuthorRequests(token),])
        .then(([usersResult, requestsResult]) =>
        {
            setUsers(usersResult.users)
            setRequests(requestsResult.requests)
        })
        .catch((error: unknown) =>
        {
            if(error instanceof ApiError)
            {
                setMessage(error.message)
            }
            else 
            {
                setMessage('Greška pri učitavanju.')
            }
        })
    }, [token])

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
