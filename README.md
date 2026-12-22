# DRS 2026/2027 · Tim 5: Platforma za planinarske staze

| Deo | Tehnologije | Uputstvo |
|---|---|---|
| Engine (`backend/`) | Python, Flask, Socket.IO, PostgreSQL, Redis | `backend/README.md` |
| Client (`frontend/`) | React, Vite, TypeScript | `frontend/README.md` |
| API dogovor | REST rute, format grešaka, WebSocket događaji | `API.md` |

## Pokretanje cele aplikacije (Docker)

Potreban je Docker Desktop (ili Docker Engine sa Compose pluginom).

1. U korenu repozitorijuma kopirati `.env.example` u `.env` i upisati `JWT_SECRET`
   (bar 32 bajta, npr. `python -c "import secrets; print(secrets.token_hex(32))"`).
2. `docker compose up --build`
3. Otvoriti http://localhost:8080

Backend pri svakom pokretanju sam primenjuje migracije baze.
Zaustavljanje: `Ctrl+C` ili `docker compose down` (`docker compose down -v` briše i bazu).

### Pristup sa drugih računara

Računari moraju biti u istoj mreži. Na računaru gde radi Docker pronaći IP adresu
(`ipconfig` na Windows-u), pa sa drugog računara otvoriti `http://<ta-adresa>:8080`.
Ako ne radi, dozvoliti portove 8080 i 5000 u Windows Firewall-u.

Backend je dostupan i direktno na portu 5000. Ako frontend radi na drugom računaru
(npr. `npm run dev`), njegovu adresu dodati u `CORS_ORIGINS` u `.env` i pokrenuti
frontend sa `BACKEND_URL=http://<adresa-backenda>:5000`.

## Razvoj

Za rad na jednom delu nije potreban ceo Docker: backend se pokreće sa `uv`
(baza i Redis iz `backend/compose.dev.yml`), a frontend sa `npm run dev`.
Vite prosleđuje `/api` i `/socket.io` na backend, isto kao nginx u Docker-u.
