"""Allow pending payment

Nilai 'pending' sudah ada di model tetapi belum pernah masuk migrasi, karena
Alembic tidak mendeteksi perubahan isi Enum. Tanpa ini MySQL menolak pesanan
yang belum dibayar.

Revision ID: 8d2e4a6c1b37
Revises: a1a4ddd52296
Create Date: 2026-12-28 21:00:00

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '8d2e4a6c1b37'
down_revision = 'a1a4ddd52296'
branch_labels = None
depends_on = None

OLD = sa.Enum('cash', 'qris', 'transfer')
NEW = sa.Enum('cash', 'qris', 'transfer', 'pending')


def upgrade():
    with op.batch_alter_table('orders', schema=None) as batch_op:
        batch_op.alter_column('payment_method', existing_type=OLD, type_=NEW, existing_nullable=True)


def downgrade():
    with op.batch_alter_table('orders', schema=None) as batch_op:
        batch_op.alter_column('payment_method', existing_type=NEW, type_=OLD, existing_nullable=True)
