from .kasir import Checkout, Repository, Sale, rupiah
from .keranjang import Cart, Product
from .pembayaran import CashPayment, PaymentRejected, QrisPayment


def main() -> None:
    catalog = Repository[Product]()
    catalog.add("A01", Product("A01", "Kopi", 12_000))
    catalog.add("B01", Product("B01", "Roti", 8_000))
    sales = Repository[Sale]()
    checkout = Checkout(sales)

    cart = Cart()
    for barcode in ("A01", "A01"):
        cart.add(catalog.get(barcode))
        print(f"Scan {barcode}")
    print(f"Total keranjang: {rupiah(cart.total)}")

    try:
        checkout.complete(cart, CashPayment(10_000))
    except PaymentRejected as error:
        print(f"Pembayaran ditolak: {error}")

    cash_sale = checkout.complete(cart, CashPayment(30_000))
    print(f"\n{sales.get(cash_sale.number).receipt()}")

    second_cart = Cart()
    second_cart.add(catalog.get("B01"))
    qris_sale = checkout.complete(second_cart, QrisPayment("QRIS-1234"))
    print(f"\n{sales.get(qris_sale.number).receipt()}")
    methods = {sale.payment.method for sale in (cash_sale, qris_sale)}
    print(f"\nMetode terpakai: {', '.join(sorted(methods))}")


if __name__ == "__main__":
    main()
