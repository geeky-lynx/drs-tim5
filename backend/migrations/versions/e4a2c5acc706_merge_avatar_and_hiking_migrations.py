"""merge avatar and hiking migrations

Revision ID: e4a2c5acc706
Revises: 00be3332fe46, 3cabc281fc9d
Create Date: 2026-12-22 11:40:59.567938

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'e4a2c5acc706'
down_revision = ('00be3332fe46', '3cabc281fc9d')
branch_labels = None
depends_on = None


def upgrade():
    pass


def downgrade():
    pass
