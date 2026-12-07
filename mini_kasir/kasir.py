from dataclasses import dataclass
from typing import Generic, Protocol, TypeVar

from .keranjang import Cart, CartLine
from .pembayaran import Payment, PaymentRejected, PaymentResult


T = TypeVar("T")


class Repository(Generic[T]):
    def __init__(self) -> None:
        self._items: dict[str, T] = {}

    def add(self, key: str, value: T) -> None:
        self._items[key] = value

    def get(self, key: str) -> T:
        return self._items[key]


@dataclass(frozen=True)
class Sale:
    number: str
    lines: tuple[CartLine, ...]
    total: int
    payment: PaymentResult

    def receipt(self) -> str:
        rows = [f"Struk {self.number}"]
        rows.extend(
            f"{line.product.name} x{line.quantity}: {rupiah(line.subtotal)}"
            for line in self.lines
        )
        rows.append(f"Total: {rupiah(self.total)} | Bayar: {self.payment.method}")
        if self.payment.change:
            rows.append(f"Kembalian: {rupiah(self.payment.change)}")
        if self.payment.reference:
            rows.append(f"Referensi: {self.payment.reference}")
        return "\n".join(rows)


class SaleWriter(Protocol):
    def add(self, key: str, value: Sale) -> None: ...


class Checkout:
    def __init__(self, sales: SaleWriter) -> None:
        self._sales = sales
        self._next_number = 1

    def complete(self, cart: Cart, payment: Payment) -> Sale:
        if not cart.lines:
            raise PaymentRejected("Keranjang kosong")
        total = cart.total
        result = payment.pay(total)
        sale = Sale(f"TRX-{self._next_number:03}", cart.lines, total, result)
        self._sales.add(sale.number, sale)
        self._next_number += 1
        return sale


def rupiah(amount: int) -> str:
    return f"Rp{amount:,}".replace(",", ".")
