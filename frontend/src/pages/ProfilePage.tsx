import {useAuth} from '../auth/context'

import {ProfileForm} from './ProfileForm'

import {AuthorRequestButton} from '../components/AuthorRequestButton'

import { ProfileAvatar } from '../components/ProfileAvatar'

export function ProfilePage()
{
    const {user} = useAuth()

    if(!user) return null 

    const genderLabels = {
        muski: 'Мuški',
        zenski: 'Ženski',
        drugo: 'Drugo',
    }

    return(
    <section className="card">
        <h1>Moj profil</h1>
        <ProfileAvatar key = {user.id} userId = {user.id}></ProfileAvatar>
        <p><strong>Ime:</strong>{' '}{user.first_name}</p>
        <p><strong>Prezime:</strong>{' '}{user.last_name}</p>
        <p><strong>Email:</strong>{' '}{user.email}</p>
        <p><strong>Datum rođenja:</strong>{' '}{user.birth_date}</p>
        <p><strong>Pol:</strong>{' '}{genderLabels[user.gender]}</p>
        <p><strong>Država:</strong>{' '}{user.country}</p>
        <p><strong>Ulica:</strong>{' '}{user.street}</p>
        <p><strong>Broj:</strong>{' '}{user.street_number}</p>
        <p><strong>Uloga:</strong>{' '}{user.role}</p>

        <h2>Izmena profila</h2>
        <ProfileForm user={user}></ProfileForm>

        <AuthorRequestButton></AuthorRequestButton>
    </section>
    )
}