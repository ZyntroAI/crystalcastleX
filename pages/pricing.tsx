import React, { useMemo, useState } from "react";

interface Tier {
  id: string;
  name: string;
  monthlyPriceThb: number;
  summary: string;
  features: string[];
}

const TIERS: readonly Tier[] = [
  {
    id: "starter",
    name: "Starter",
    monthlyPriceThb: 4900,
    summary: "Offline-capable ClientHub MVP & print-ready quotes",
    features: ["Local/JSON quote drafts", "PDF/@media print sheet", "Basic health check"],
  },
  {
    id: "growth",
    name: "Growth",
    monthlyPriceThb: 14900,
    summary: "Multi-agent governance, CI/CD gates & SHA verification",
    features: ["CODEOWNERS & PR guards", "Automated draft releases", "Smoke & cache assertions"],
  },
];

export default function PricingPage(): React.JSX.Element {
  const [selectedId, setSelectedId] = useState<string>("starter");
  const [includeVat, setIncludeVat] = useState<boolean>(true);

  const quote = useMemo(() => {
    const tier = TIERS.find((t) => t.id === selectedId) ?? TIERS[0];
    const subtotal = tier.monthlyPriceThb;
    const vat = includeVat ? Math.round(subtotal * 0.07) : 0;
    return { tier, subtotal, vat, total: subtotal + vat };
  }, [selectedId, includeVat]);

  return (
    <main className="pricing-page">
      <header className="pricing-header no-print">
        <h1>CrystalCastle X Plans</h1>
        <label>
          <input
            type="checkbox"
            checked={includeVat}
            onChange={(e) => setIncludeVat(e.target.checked)}
          />
          Include VAT 7%
        </label>
      </header>

      <section className="tier-grid no-print" aria-label="Pricing tiers">
        {TIERS.map((tier) => (
          <button
            key={tier.id}
            type="button"
            onClick={() => setSelectedId(tier.id)}
            aria-pressed={tier.id === selectedId}
          >
            <strong>{tier.name}</strong>
            <span>{tier.monthlyPriceThb.toLocaleString("en-US")} THB/mo</span>
            <p>{tier.summary}</p>
          </button>
        ))}
      </section>

      <section id="printQuoteSheet" className="quote-sheet">
        <h2>Quote Summary — {quote.tier.name}</h2>
        <p>Subtotal: {quote.subtotal.toLocaleString("en-US")} THB</p>
        <p>VAT (7%): {quote.vat.toLocaleString("en-US")} THB</p>
        <p>
          <strong>Total: {quote.total.toLocaleString("en-US")} THB</strong>
        </p>
        <button type="button" className="no-print" onClick={() => window.print()}>
          Print / Save PDF
        </button>
      </section>
    </main>
  );
}
