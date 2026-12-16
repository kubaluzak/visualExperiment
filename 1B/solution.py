from dataclasses import dataclass


@dataclass(frozen=True)
class Customer:
    name: str
    age: int
    arrival_minute: int
    shopping_list: tuple[str, ...]


def can_enter(customer: Customer) -> bool:
    # TODO
    return True


def build_basket(
    customer: Customer,
    available_products: tuple[str, ...]
) -> tuple[str, ...]:
    # TODO
    return customer.shopping_list


def choose_checkout(
    customer: Customer,
    basket: tuple[str, ...]
) -> int | None:
    # TODO
    return None