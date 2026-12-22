# Engine (Flask + Socket.IO). Pokreće se kroz compose.yml u korenu repozitorijuma.
FROM python:3.15-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Prvo samo zavisnosti, da se ne instaliraju ponovo pri svakoj izmeni koda
COPY pyproject.toml uv.lock .python-version README.md ./
RUN uv sync --frozen --no-dev --no-install-project

COPY . .
RUN uv sync --frozen --no-dev

ENV PATH="/app/.venv/bin:$PATH" \
    HOST=0.0.0.0 \
    PORT=5000
EXPOSE 5000

# Pri svakom pokretanju primeni migracije, pa pokreni server.
# Jedan proces sa nitima: Socket.IO veze ostaju na istom procesu, a događaji iz
# drugih procesa (worker-i) stižu kroz Redis (SOCKETIO_MESSAGE_QUEUE).
CMD ["sh", "-c", "flask --app backend db upgrade && exec gunicorn --worker-class gthread --workers 1 --threads 100 --bind 0.0.0.0:5000 --access-logfile - 'backend:create_app()'"]
