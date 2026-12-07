import unittest

from mini_kasir.kasir import Checkout, Repository, Sale
from mini_kasir.keranjang import Cart, Product
from mini_kasir.pembayaran import (
    CashPayment,
    Payment,
    PaymentRejected,
    PaymentResult,
    QrisPayment,
)


class KasirTest(unittest.TestCase):
    def setUp(self):
        self.catalog = Repository[Product]()
        self.catalog.add("A01", Product("A01", "Kopi", 12_000))
        self.cart = Cart()
        for _ in range(2):
            self.cart.add(self.catalog.get("A01"))
        self.sales = Repository[Sale]()
        self.checkout = Checkout(self.sales)

    def test_scan_ganda_dan_bayar_tunai(self):
        sale = self.checkout.complete(self.cart, CashPayment(30_000))
        self.assertEqual(sale.total, 24_000)
        self.assertEqual(sale.payment.change, 6_000)
        self.assertEqual(sale.lines[0].quantity, 2)
        self.assertEqual(sale.lines[0].product.name, "Kopi")
        self.assertIs(self.sales.get(sale.number), sale)
        self.assertIn("Kopi x2", sale.receipt())

    def test_pembayaran_gagal_tidak_disimpan(self):
        with self.assertRaisesRegex(PaymentRejected, "Uang diterima kurang"):
            self.checkout.complete(self.cart, CashPayment(10_000))
        with self.assertRaises(KeyError):
            self.sales.get("TRX-001")
        sale = self.checkout.complete(self.cart, QrisPayment("QRIS-1234"))
        self.assertEqual(sale.number, "TRX-001")
        self.assertEqual(sale.payment.reference, "QRIS-1234")

    def test_checkout_cukup_memanggil_kontrak_simpan(self):
        saved: list[Sale] = []

        class Recorder:
            def add(self, key: str, value: Sale) -> None:
                saved.append(value)

        sale = Checkout(Recorder()).complete(self.cart, CashPayment(24_000))
        self.assertEqual(saved, [sale])

    def test_strategi_baru_dapat_ditambahkan(self):
        class MemberCredit(Payment):
            def pay(self, total: int) -> PaymentResult:
                return PaymentResult("Kredit member", reference=f"KREDIT-{total}")

        sale = self.checkout.complete(self.cart, MemberCredit())
        self.assertEqual(sale.payment.method, "Kredit member")


if __name__ == "__main__":
    unittest.main()
