"""После alembic upgrade head проверяем оба ограничения прямым UPDATE."""

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from db import engine
from models import Product, User


def check_limit(model, column, constraint):
    query = select(column).where(model.id == 1)
    with engine.connect() as connection:
        before = connection.execute(query).scalar_one()

    print(f"{column}: до = {before}")
    try:
        with engine.begin() as connection:
            connection.execute(
                update(model).where(model.id == 1).values({column: column - (before + 1)})
            )
            # Исключение откатит тестовое списание и при отсутствии ограничения.
            raise AssertionError(f"База приняла отрицательное значение: {column}")
    except IntegrityError as error:
        if error.orig.pgcode != "23514" or error.orig.diag.constraint_name != constraint:
            raise
        print("Отказ PostgreSQL:", error.orig.pgcode, error.orig.diag.message_primary)

    with engine.connect() as connection:
        after = connection.execute(query).scalar_one()
    print(f"{column}: после = {after}")
    if before != after:
        raise AssertionError("Значение изменилось после отказа")


if __name__ == "__main__":
    check_limit(User, User.balance, "ck_users_balance_nonnegative")
    check_limit(Product, Product.stock, "ck_products_stock_nonnegative")
    print("Оба ограничения сработали. Данные не изменились.")
