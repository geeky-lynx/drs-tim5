import{useState} from 'react'
import{useAuth} from '../auth/context'
import{requestAuthorRole} from '../api/users'
import{ApiError} from '../api/client'

export function AuthorRequestButton(){
    const{user, token} = useAuth()
    const[message, setMessage] = useState('')
    const[sending, setSending] = useState(false)

    async function handleRequest(){
        if(!token) return 
        setSending(true)
        setMessage('')

        try{
            await requestAuthorRole(token)
            setMessage('Zahtev je poslat i čeka odobrenje.')
        }
        catch(error){
            if(error instanceof ApiError){
                setMessage(error.message)
            }
            else{
            setMessage('Došlo je do greške!')
            }
        }
        finally{
            setSending(false)
        }
    }

    if(user?.role !== 'planinar') return null 

    return (
        <div>
            <h2>Uloga autora</h2>

            <button type="button" onClick={handleRequest} disabled={sending}>
                {sending ? 'Slanje…' : 'Zatraži ulogu autora'}
            </button>

            {message && <p role="status">{message}</p>}
        </div>
    )
}