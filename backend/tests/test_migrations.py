from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory

MIGRATIONS = Path(__file__).resolve().parent.parent / "migrations"


def test_migrations_have_single_head():
    # Dve migracije sa istim roditeljem (npr. iz dve grane) prave dve "glave" i tada
    # `flask db upgrade` odbija da radi. Rešenje: `uv run flask --app backend db merge heads`.
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS))
    heads = ScriptDirectory.from_config(config).get_heads()
    assert len(heads) == 1, f"Više glava migracija: {heads}"
