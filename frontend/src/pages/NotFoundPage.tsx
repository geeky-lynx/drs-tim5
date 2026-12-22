import { Link } from 'react-router'

export function NotFoundPage() {
  return (
    <section className="card">
      <h1>Stranica nije pronađena</h1>
      <p>
        <Link to="/">Nazad na početnu</Link>
      </p>
    </section>
  )
}
