# Frontend

React + TypeScript + Vite. Potreban je Node 22 ili noviji. Komande se pokreću iz foldera `frontend`.

## Pokretanje

1. Pokrenuti backend (vidi `backend/README.md`).
2. `npm install`
3. `npm run dev`, pa otvoriti http://localhost:5173

Vite prosleđuje zahteve za `/api` i `/socket.io` backendu na `http://127.0.0.1:5000`.
Druga adresa se zadaje promenljivom `BACKEND_URL`.

## Provere

- `npm test`: testovi
- `npm run typecheck`: provera tipova
- `npm run lint`: lint
- `npm run build`: produkcioni build u `dist`
