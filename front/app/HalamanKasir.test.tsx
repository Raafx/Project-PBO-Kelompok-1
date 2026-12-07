import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import HalamanKasir from "./HalamanKasir";
import { ApiRequestError, loadSaleQuote, saveCheckout } from "./api";

vi.mock("./api", async (importOriginal) => {
  const api = await importOriginal<typeof import("./api")>();
  return {
    ...api,
    isApiConfigured: true,
    loadProducts: vi.fn().mockResolvedValue([{
      id: "product-1", barcode: "DEMO-01", name: "Teh Demo",
      category: "Minuman", location: "A1", price: 20_000, stock: 10,
      image_url: null,
    }]),
    loadPosConfig: vi.fn().mockResolvedValue({
      store_name: "MYMARKET", payment_methods: ["cash"],
      tax_rate: 0, tax_included: true, receipt_paper: "80",
    }),
    loadHolds: vi.fn().mockResolvedValue([]),
    loadCurrentShift: vi.fn().mockResolvedValue(null),
    loadCashierSales: vi.fn().mockResolvedValue([]),
    updateLiveTransaction: vi.fn().mockResolvedValue(undefined),
    loadSaleQuote: vi.fn(),
    saveCheckout: vi.fn(),
  };
});

afterEach(() => localStorage.clear());

it("starts with an empty cart and reconfirms a changed total before saving", async () => {
  localStorage.setItem("mymarket_user", JSON.stringify({
    employee_code: "KASIR03", full_name: "Kasir Demo", permissions: ["pos.access"],
  }));
  const quote = { subtotal: 20_000, discount: 5_000, tax: 0, total: 15_000 };
  const revised = { ...quote, discount: 8_000, total: 12_000 };
  vi.mocked(loadSaleQuote).mockResolvedValueOnce(quote).mockResolvedValueOnce(revised);
  vi.mocked(saveCheckout)
    .mockRejectedValueOnce(new ApiRequestError("Total berubah", 409))
    .mockResolvedValueOnce({
      ...revised, id: "sale-1", transaction_no: "TRX-DEMO",
      payment: { change_amount: 0 },
    });

  render(<HalamanKasir />);
  const pay = screen.getByRole("button", { name: /Bayar \/ selesaikan/ });
  expect(pay).toBeDisabled();
  expect(loadSaleQuote).not.toHaveBeenCalled();

  await screen.findByRole("button", { name: "Tambah Teh Demo" });
  const scanner = screen.getByRole("textbox", { name: /Scan barcode/ });
  fireEvent.change(scanner, { target: { value: "demo-01" } });
  expect(screen.getByText(/Enter: Teh Demo/)).toBeInTheDocument();
  fireEvent.keyDown(scanner, { key: "Enter" });
  await waitFor(() => expect(pay).toBeEnabled());
  expect(screen.getByText("Rp5.000", { selector: "dd" })).toBeInTheDocument();

  fireEvent.click(pay);
  await waitFor(() => expect(loadSaleQuote).toHaveBeenCalledTimes(2));
  expect(saveCheckout).toHaveBeenCalledTimes(1);
  expect(saveCheckout).toHaveBeenNthCalledWith(
    1, expect.objectContaining({
      expected_total: 15_000, payment: expect.objectContaining({ received_amount: 15_000 }),
    }), expect.any(String),
  );
  await waitFor(() => expect(pay).toBeEnabled());
  fireEvent.click(pay);
  expect(await screen.findByText("TRX-DEMO")).toBeInTheDocument();
  expect(saveCheckout).toHaveBeenNthCalledWith(
    2, expect.objectContaining({
      expected_total: 12_000, payment: expect.objectContaining({ received_amount: 12_000 }),
    }), vi.mocked(saveCheckout).mock.calls[0][1],
  );
});
