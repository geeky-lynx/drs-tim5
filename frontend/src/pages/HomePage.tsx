import { useAuth } from '../auth/context'

export function HomePage() {
  const { user } = useAuth()
  if (!user) return null
  return (
    <section className="card">
      <h1>Zdravo, {user.first_name}!</h1>
      <p>
        Prijavljen si kao <strong>{user.email}</strong>, uloga:{' '}
        <strong>{user.role}</strong>.
      </p>
    </section>
  )
}
