"""Покупка одной единицы товара в одной транзакции."""

from models import Order, Product, User


class OutOfStockError(Exception):
    pass


class InsufficientFundsError(Exception):
    pass


def create_order(session, user_id, product_id):
    with session.begin():
        # Порядок блокировки для всех покупок один: покупатель, затем товар.
        # Обновляем и объекты, уже загруженные в текущую сессию.
        user = session.get(User, user_id, with_for_update=True, populate_existing=True)
        if user is None:
            raise LookupError("Пользователь не найден")

        product = session.get(
            Product, product_id, with_for_update=True, populate_existing=True
        )
        if product is None:
            raise LookupError("Товар не найден")
        if product.stock <= 0:
            raise OutOfStockError("Товара нет в наличии")
        if user.balance < product.price:
            raise InsufficientFundsError("Недостаточно средств")

        user.balance -= product.price
        product.stock -= 1
        session.add(Order(user_id=user_id, product_id=product_id, amount=product.price))
