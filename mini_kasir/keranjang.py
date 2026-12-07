from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    barcode: str
    name: str
    price: int


@dataclass(frozen=True)
class CartLine:
    product: Product
    quantity: int

    @property
    def subtotal(self) -> int:
        return self.product.price * self.quantity


class Cart:
    def __init__(self) -> None:
        self._lines: dict[str, CartLine] = {}

    def add(self, product: Product) -> None:
        current = self._lines.get(product.barcode)
        quantity = current.quantity + 1 if current else 1
        self._lines[product.barcode] = CartLine(product, quantity)

    @property
    def lines(self) -> tuple[CartLine, ...]:
        return tuple(self._lines.values())

    @property
    def total(self) -> int:
        return sum(line.subtotal for line in self.lines)
