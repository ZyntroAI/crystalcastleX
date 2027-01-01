import assert from "node:assert/strict";
import test from "node:test";

function calculateQuote({ subtotal, discountPct = 0, includeVat = true }) {
  const safeSubtotal = Math.max(0, Number(subtotal) || 0);
  const safeDiscount = Math.min(100, Math.max(0, Number(discountPct) || 0));
  const discountAmount = safeSubtotal * (safeDiscount / 100);
  const afterDiscount = safeSubtotal - discountAmount;
  const vatAmount = includeVat ? afterDiscount * 0.07 : 0;
  const total = afterDiscount + vatAmount;

  return {
    subtotal: safeSubtotal,
    discountAmount,
    afterDiscount,
    vatAmount,
    total,
  };
}

test("calculateQuote computes discount and 7% VAT accurately", () => {
  const res = calculateQuote({ subtotal: 50000, discountPct: 10, includeVat: true });
  assert.equal(res.discountAmount, 5000);
  assert.equal(res.afterDiscount, 45000);
  assert.equal(res.vatAmount, 3150);
  assert.equal(res.total, 48150);
});

test("calculateQuote clamps invalid inputs safely", () => {
  const res = calculateQuote({ subtotal: -100, discountPct: 150, includeVat: false });
  assert.equal(res.subtotal, 0);
  assert.equal(res.discountAmount, 0);
  assert.equal(res.vatAmount, 0);
  assert.equal(res.total, 0);
});
