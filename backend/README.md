# Backend

Potrebni su `uv` i Docker. Komande se pokreću iz foldera `backend`.

## Prvo pokretanje

1. Kopirati `.env.example` u `.env`.
2. Napraviti JWT tajnu i upisati je u `.env` kao `JWT_SECRET`:
   `uv run python -c "import secrets; print(secrets.token_hex(32))"`
3. Pokrenuti bazu i Redis: `docker compose -f compose.dev.yml up -d --wait`
4. Napraviti tabele: `uv run flask --app backend db upgrade`
5. Pokrenuti server na portu 5000: `uv run backend`

## Testovi

`uv run pytest`

Testovi koriste posebnu bazu `drs_test` i Redis bazu 15, koje se pri tome brišu.

## Izmena modela

`uv run flask --app backend db migrate -m "opis"`, pa `uv run flask --app backend db upgrade`.
