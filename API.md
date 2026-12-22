# API dogovor (Engine ↔ Client)

Zajednička pravila za sve delove projekta. Ko doda novu rutu ili događaj, upiše je ovde
u istom commitu.

## Opšta pravila

- Sve rute su pod `/api`. Telo zahteva i odgovora je JSON (osim slanja slika, `multipart/form-data`).
- Polja su u `snake_case` (npr. `first_name`, `birth_date`), datumi u formatu `GGGG-MM-DD`,
  vreme u ISO 8601 (`2026-12-20T13:45:00+00:00`).
- Prijavljeni korisnik šalje token u zaglavlju: `Authorization: Bearer <token>`.
- Uloge: `planinar`, `autor`, `administrator`.
- Jedan resurs vraća se pod svojim imenom (`{"user": {...}}`), lista u množini (`{"users": [...]}`).
- Kreiranje vraća `201`, brisanje `204` bez tela.

### Format greške (isti za sve rute)

```json
{
  "error": {
    "code": "validation_error",
    "message": "Podaci nisu ispravni.",
    "fields": { "email": "Email adresa nije ispravna." }
  }
}
```

`fields` postoji samo kod grešaka validacije, ključ je ime polja iz zahteva. Frontend ga prikazuje
ispod odgovarajućeg polja u formi, a `message` prikazuje kao opštu poruku.

| Status | Značenje | Šta frontend radi |
|---|---|---|
| 400 | Telo nije ispravan JSON | poruka |
| 401 | Nije prijavljen / token istekao ili opozvan | odjava i preusmerenje na prijavu |
| 403 | Nema dozvolu | poruka |
| 404 | Ne postoji | poruka / stranica „nije pronađeno“ |
| 409 | Konflikt (npr. zauzet email) | poruka uz polje |
| 422 | Greška validacije (`fields`) | poruke uz polja |
| 429 | Blokirana prijava (`Retry-After` zaglavlje u sekundama) | poruka sa vremenom |

## Rute

### Opšte
| Metoda | Ruta | Pristup | Opis |
|---|---|---|---|
| GET | `/api/health` | svi | `{status, database, redis}`; 503 ako nešto ne radi |

### Autentifikacija (osoba 1)
| Metoda | Ruta | Pristup | Telo → odgovor |
|---|---|---|---|
| POST | `/api/auth/register` | svi | podaci korisnika + `password` → `201 {user}` |
| POST | `/api/auth/login` | svi | `{email, password}` → `{token, user}` |
| POST | `/api/auth/logout` | prijavljen | → `204` (token ide na crnu listu) |
| GET | `/api/auth/me` | prijavljen | → `{user}` |

### Korisnici i uloge (osoba 2)
| Metoda | Ruta | Pristup | Telo → odgovor |
|---|---|---|---|
| PATCH | `/api/users/me` | prijavljen | izmenjena polja → `{user}` |
| POST | `/api/users/me/author-request` | planinar | → `{id, status}` |
| GET | `/api/admin/users` | administrator | → `{users}` |
| DELETE | `/api/admin/users/<id>` | administrator | → `204` |
| GET | `/api/admin/author-requests` | administrator | → `{requests}` |
| PATCH | `/api/admin/author-requests/<id>` | administrator | `{decision: "approve"\|"reject", reason?}` → `{id, status, rejection_reason}` |

### Planinarske staze (osoba 3)
Predlog, popuniti pri implementaciji:

| Metoda | Ruta | Pristup |
|---|---|---|
| GET | `/api/trails` | svi |
| GET | `/api/trails/<id>` | svi |
| POST | `/api/trails` | autor |
| PATCH | `/api/trails/<id>` | autor te staze |
| DELETE | `/api/trails/<id>` | autor te staze |

## Objekat `user`

```json
{
  "id": 1, "first_name": "Ana", "last_name": "Anić", "email": "ana@example.com",
  "birth_date": "2002-05-14", "gender": "zenski", "country": "Srbija",
  "street": "Glavna", "street_number": "12a", "role": "planinar",
  "created_at": "2026-12-20T12:00:00+00:00"
}
```
`gender`: `muski`, `zenski`, `drugo`.

## WebSocket (Socket.IO)

Klijent se povezuje na isti server kao REST: `io(URL, { auth: { token } })`.
Bez ispravnog tokena veza se odbija. Pri odjavi (`POST /api/auth/logout`) server
zatvara sve WebSocket veze otvorene tim tokenom. Server šalje:

| Događaj | Kome | Sadržaj |
|---|---|---|
| `notification` | jednom korisniku | `{type, message, data}` |
| `admin_event` | svim administratorima | `{type, data}` |
| `author_request_created` | svim administratorima | `{id, user_id}` (šalje `users/routes.py`; isto što i `admin_event` istog tipa, dogovoriti koji frontend koristi) |

Vrste (`type`) koje postoje:

| type | Događaj | data |
|---|---|---|
| `author_request_created` | `admin_event` | isti oblik kao stavka iz `GET /api/admin/author-requests` |
| `author_request_reviewed` | `admin_event` | `{id, status}` |
| `author_request_reviewed` | `notification` | `{id, status, role, rejection_reason}` |
| `trail_crossing` *(osoba 3, predlog)* | `notification` | `{trail_id, trail_name, user}` |
| `storm_warning` *(worker, predlog)* | `notification` | `{trail_id, trail_name, kind}` |

U backendu se događaji šalju funkcijama iz `backend/realtime.py`:
`notify_user(user_id, type, message, data)`, `notify_users(ids, ...)`, `notify_admins(type, data)`.
Zaseban proces (worker) koristi `external_emitter(REDIS_URL)`, a poruka ide kroz Redis do servera.
