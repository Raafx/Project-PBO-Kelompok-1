# MYMARKET Mini

Contoh kasir terminal berbasis Python 3.10+. Data katalog dan transaksi tersimpan
di memori selama program berjalan. QRIS memakai referensi simulasi.

Jalankan dari root workspace.

```powershell
python -m mini_kasir
python -m unittest mini_kasir.test_kasir -v
```

Program memindai kopi Rp12.000 dua kali. Pembayaran Rp10.000 ditolak.
Pembayaran tunai berikutnya sebesar Rp30.000 menghasilkan struk TRX-001 dengan
kembalian Rp6.000. Transaksi roti Rp8.000 menghasilkan struk TRX-002 melalui QRIS.

| Materi | Lokasi dan alur |
| --- | --- |
| Pengenalan PBO | `__main__.py` merakit katalog, keranjang, pembayaran, dan checkout sebagai objek yang bekerja sama. |
| Kelas dan objek, atribut dan method | `keranjang.py` membentuk `Product` dan `CartLine`. Method `Cart.add()` menambah barang dan properti `CartLine.subtotal` menghitung harga baris. |
| Enkapsulasi | `Cart._lines` merupakan detail internal. Properti `lines` memberi snapshot tuple berisi `CartLine` yang immutable. |
| Relasi dan UML | `Cart` mengelola beberapa `CartLine`. Satu `CartLine` merujuk ke satu `Product`. `Sale` menyimpan snapshot barang serta satu `PaymentResult`. |
| Pewarisan dan abstraksi | `pembayaran.py` memiliki kelas abstrak `Payment` dan dua turunan yang mengimplementasikan `pay()`. `SaleWriter` di `kasir.py` merupakan antarmuka struktural. |
| Polimorfisme | `Checkout.complete()` memanggil `payment.pay(total)`. Tunai menghitung kembalian dan QRIS menyimpan referensi. |
| Exception handling | `CashPayment.pay()` melempar `PaymentRejected` saat uang kurang. `__main__.py` menangkapnya. Penyimpanan dijalankan setelah `pay()` berhasil. |
| Koleksi | `Cart._lines` memakai dict agar barcode yang sama menambah kuantitas. `Sale.lines` menggunakan tuple dan `Sale.receipt()` menyusun teks dengan list. Demo memakai set untuk daftar metode bayar unik. |
| Generics | `Repository[T]` digunakan sebagai `Repository[Product]` untuk katalog dan `Repository[Sale]` untuk hasil penjualan. |
| SRP | `keranjang.py` mengurus barang, `pembayaran.py` aturan pembayaran, dan `Checkout` mengatur penyelesaian transaksi. |
| OCP | Metode bayar baru dapat menurunkan `Payment` dan digunakan oleh `Checkout.complete()`. |
| LSP | Tunai dan QRIS dapat digunakan di parameter `payment` dengan kontrak hasil `PaymentResult` atau exception `PaymentRejected`. |
| ISP | `Checkout` hanya membutuhkan `SaleWriter.add()`. Operasi baca tetap digunakan oleh kode yang membutuhkan struk. |
| DIP | Konstruktor `Checkout(sales: SaleWriter)` menerima abstraksi. Demo memasangkan repository dan tes memasangkan `Recorder`. |

```mermaid
classDiagram
    Cart "1" *-- "0..*" CartLine
    CartLine "0..*" --> "1" Product
    Sale "1" --> "1..*" CartLine : snapshot
    Sale "1" *-- "1" PaymentResult
    Payment <|-- CashPayment
    Payment <|-- QrisPayment
    Checkout ..> Payment
    Checkout --> SaleWriter
    SaleWriter <|.. Repository
```
