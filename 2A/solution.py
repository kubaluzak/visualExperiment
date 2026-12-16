from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    name: str
    products: tuple[str, ...]


PRODUCT_WEIGHTS = {
    'book': 1,
    'laptop': 3,
    'monitor': 5,
    'chair': 8,
    'printer': 6,
    'phone': 1,
}

FRAGILE_PRODUCTS = ('laptop', 'monitor', 'phone')


def calculate_weight(order: Order) -> int:
    # TODO
    return 0


def pack_boxes(order: Order) -> tuple[tuple[str, ...], ...]:
    # TODO
    return ()


def calculate_shipping(
    total_weight: int,
    boxes: tuple[tuple[str, ...], ...]
) -> float:
    # TODO
    return 0.0