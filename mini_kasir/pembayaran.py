from abc import ABC, abstractmethod
from dataclasses import dataclass


class PaymentRejected(ValueError):
    """Pembayaran tidak memenuhi aturan metode yang dipilih."""


@dataclass(frozen=True)
class PaymentResult:
    method: str
    change: int = 0
    reference: str | None = None


class Payment(ABC):
    @abstractmethod
    def pay(self, total: int) -> PaymentResult:
        """Kembalikan hasil pembayaran atau lempar PaymentRejected."""


class CashPayment(Payment):
    def __init__(self, received: int) -> None:
        self.received = received

    def pay(self, total: int) -> PaymentResult:
        if self.received < total:
            raise PaymentRejected("Uang diterima kurang")
        return PaymentResult("Tunai", change=self.received - total)


class QrisPayment(Payment):
    def __init__(self, reference: str) -> None:
        self.reference = reference.strip()

    def pay(self, total: int) -> PaymentResult:
        if not self.reference:
            raise PaymentRejected("Nomor referensi QRIS wajib diisi")
        return PaymentResult("QRIS", reference=self.reference)
