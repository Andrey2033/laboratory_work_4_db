"""Запретить отрицательный баланс и отрицательный остаток товара."""

from alembic import op

revision = "743a3fa4922a"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_check_constraint("ck_users_balance_nonnegative", "users", "balance >= 0")
    op.create_check_constraint("ck_products_stock_nonnegative", "products", "stock >= 0")


def downgrade():
    op.drop_constraint("ck_products_stock_nonnegative", "products", type_="check")
    op.drop_constraint("ck_users_balance_nonnegative", "users", type_="check")
