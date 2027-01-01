import {useState, type FormEvent, type ChangeEvent} from 'react'
import {useAuth} from '../auth/context'
import { ApiError } from '../api/client'
import {Field } from '../components/Field'
import type { User } from '../api/types'

export function ProfileForm({user}: {user: User})
{
    const {saveProfile} = useAuth()

    const[data, setData] = useState({first_name: user.first_name, last_name: user.last_name, email: user.email, birth_date: user.birth_date, gender: user.gender, country: user.country, street: user.street, street_number: user.street_number, })

    const[message, setMessage] = useState('')
    const[saving, setSaving] = useState(false)

    function update(event: ChangeEvent<HTMLInputElement | HTMLSelectElement>){
        const{name, value} = event.target 
        setData((current) => ({...current, [name]: value}))
    }

    async function handleSubmit(event: FormEvent<HTMLFormElement>){
        event.preventDefault()
        setMessage('')
        setSaving(true)

        try{
            await saveProfile(data)
            setMessage('Profil je uspešno izmenjen!')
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
            setSaving(false)
        }
    }

     return (
    <form onSubmit={handleSubmit}>
      <Field label="Ime" name="first_name" value={data.first_name} onChange={update} required />
      <Field label="Prezime" name="last_name" value={data.last_name} onChange={update} required />
      <Field label="Email" name="email" type="email" value={data.email} onChange={update} required />
      <Field label="Datum rođenja" name="birth_date" type="date" value={data.birth_date} onChange={update} required />
      <label className="field">
        <span>Pol</span>
        <select name="gender" value={data.gender} onChange={update} required>
            <option value="muski">Muški</option>
            <option value="zenski">Ženski</option>
            <option value="drugo">Drugo</option>
        </select>
      </label>
      <Field label="Država" name="country" value={data.country} onChange={update} required />
      <Field label="Ulica" name="street" value={data.street} onChange={update} required />
      <Field label="Broj" name="street_number" value={data.street_number} onChange={update} required />

      {message && <p role="status">{message}</p>}

      <button type="submit" disabled={saving}>
        {saving ? 'Čuvanje…' : 'Sačuvaj izmene'}
      </button>
    </form>
  )
}