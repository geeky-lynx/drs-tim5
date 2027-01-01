import{useEffect, useState, type FormEvent} from 'react'
import { useAuth } from '../auth/context'
import {fetchAvatar, uploadAvatar } from '../api/users'
import { ApiError } from '../api/client'

export function ProfileAvatar({ userId }: { userId: number }){
    const { token } = useAuth()
    const[avatarUrl, setAvatarUrl] = useState<string | null>(null)
    const[file, setFile] = useState<File | null>(null)
    const[message, setMessage] = useState('')
    const[saving, setSaving] = useState(false)
    const[refresh, setRefresh] = useState(0)

    useEffect(() => {
        if(!token) return
        let active = true 
        let objectUrl: string | null = null 

        fetchAvatar(userId, token).then((blob) => {
            if(!active) return 
            objectUrl = URL.createObjectURL(blob)
            setAvatarUrl(objectUrl)
        })
        .catch((error: unknown) => {
            if(!active) return 
            setAvatarUrl(null)
            if(!(error instanceof ApiError && error.status === 404)) {
                setMessage('Fotografija nije učitana!')
            }
        })

        return () => {
            active = false

            if(objectUrl) {
                URL.revokeObjectURL(objectUrl)
            }
        }
    }, [userId, token, refresh])

    async function handleUpload(event: FormEvent<HTMLFormElement>) {
        event.preventDefault()

        if(!file || !token) return 
        if(!['image/jpeg', 'image/png'].includes(file.type)) {
            setMessage('Dozvoljeni formati su JPEG i PNG!')
            return
        }
        if(file.size > 2 * 1024 * 1024)
        {
            setMessage('Slika može imati najviše 2MB!')
            return 
        }

        const form = event.currentTarget
        setSaving(true)
        setMessage('')
        
        try{
            await uploadAvatar(file, token)
            setRefresh((current) => current + 1)
            setMessage('Profilna slika je uspešno sačuvana!')
            setFile(null)
            form.reset()
        }
        catch(error)
        {
            setMessage(error instanceof ApiError ? error.message : 'Dodavanje slike nije uspelo.')
        }
        finally 
        {
            setSaving(false)
        }
    }

    return (
        <div>
            {avatarUrl ? (
                <img
                    src={avatarUrl}
                    alt="Profilna fotografija"
                    className="profile-avatar"
                />
            ) : (
                <p>Nema profilne fotografije.</p>
            )}

            <form onSubmit={handleUpload}>
                <input
                    type="file"
                    accept="image/jpeg,image/png"
                    onChange={(event) =>
                        setFile(event.target.files?.[0] ?? null)
                    }
                    disabled={saving}
                />

                <button type="submit" disabled={!file || saving}>
                    {saving ? 'Čuvanje…' : 'Sačuvaj fotografiju'}
                </button>
            </form>

            {message && <p role="status">{message}</p>}
        </div>
    )
}