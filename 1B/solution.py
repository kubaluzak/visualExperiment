"""Implement the four functions according to README.md."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Customer:
    name: str
    age: int
    arrival_minute: int
    shopping_list: tuple[str, ...]

@dataclass(frozen=True)
class Checkout:
    number: int
    kind: str
    is_open: bool
    queue: tuple[int, ...]


def can_enter(customer: Customer) -> bool:
    # TODO
    return True


def build_basket(customer: Customer, available_products: tuple[str, ...]) -> tuple[str, ...]:
    # TODO
    return customer.shopping_list


def eligible_checkouts(customer: Customer, basket: tuple[str, ...], checkouts: tuple[Checkout, ...]) -> tuple[Checkout, ...]:
    # TODO
    return checkouts


def choose_checkout(checkouts: tuple[Checkout, ...]) -> int | None:
    # TODO
    return checkouts[0].number if checkouts else None
