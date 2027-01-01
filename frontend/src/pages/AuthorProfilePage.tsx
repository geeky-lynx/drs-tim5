import { useEffect, useState } from 'react'
import { useParams } from 'react-router'
import { useAuth } from '../auth/context'
import { fetchAuthorProfile, fetchAvatar, type AuthorProfile } from '../api/users'
import { ApiError } from '../api/client'

export function AuthorProfilePage() {
    const { id } = useParams()
    const { token } = useAuth()

    const [author, setAuthor] = useState<AuthorProfile | null>(null)
    const [avatarUrl, setAvatarUrl] = useState<string | null>(null)
    const [error, setError] = useState('')

    useEffect(() => {
        if (!token) return

        let active = true
        let objectUrl: string | null = null

        setAuthor(null)
        setAvatarUrl(null)
        setError('')

        fetchAuthorProfile(Number(id), token)
            .then(({ author }) => {
                if (active) setAuthor(author)
            })
            .catch((error: unknown) => {
                if (active) {
                    setError(error instanceof ApiError
                        ? error.message
                        : 'Profil nije učitan.')
                }
            })

        fetchAvatar(Number(id), token)
            .then((blob) => {
                if (!active) return
                objectUrl = URL.createObjectURL(blob)
                setAvatarUrl(objectUrl)
            })
            .catch(() => {
                if (active) setAvatarUrl(null)
            })

        return () => {
            active = false

            if (objectUrl) {
                URL.revokeObjectURL(objectUrl)
            }
        }
    }, [id, token])

    if (error) return <p role="alert">{error}</p>
    if (!author) return <p>Učitavanje profila...</p>

    return (
        <section className="card">
            <h1>{author.first_name} {author.last_name}</h1>

            {avatarUrl && (
                <img
                    src={avatarUrl}
                    alt="Profilna fotografija autora"
                    className="profile-avatar"
                />
            )}

            <p>Država: {author.country}</p>

            <p>
                Član od: {new Date(author.created_at).toLocaleDateString('sr-Latn-RS')}
            </p>

            <p>Broj objavljenih staza: {author.trail_count}</p>

            <p>
                Prosečna ocena: {author.average_rating ?? 'Nema ocena'}
            </p>

            <h2>Objavljene staze</h2>

            {author.trails.length === 0 && (
                <p>Autor još nije objavio nijednu stazu.</p>
            )}

            {author.trails.map((trail) => (
                <p key={trail.id}>
                    {trail.name ?? trail.mountain ?? trail.kind}
                </p>
            ))}
        </section>
    )
}