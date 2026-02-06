import { useState } from "react";
import { fetchMarketSummary, MarketSummary } from "../api";
import StatCard from "../components/StatCard";

export default function MarketSummaryPage() {
  const [city, setCity] = useState("");
  const [state, setState] = useState("");
  const [minSqft, setMinSqft] = useState("");
  const [maxSqft, setMaxSqft] = useState("");
  const [summary, setSummary] = useState<MarketSummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async () => {
    setError(null);
    setLoading(true);
    setSummary(null);
    try {
      if (!city || !state) {
        throw new Error("City and state are required.");
      }
      const params = new URLSearchParams();
      params.set("city", city);
      params.set("state", state);
      if (minSqft) params.set("min_sqft", minSqft);
      if (maxSqft) params.set("max_sqft", maxSqft);
      const data = await fetchMarketSummary(params);
      setSummary(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load summary.");
    } finally {
      setLoading(false);
    }
  };

  const breakdown = summary?.lease_type_breakdown ?? {};

  return (
    <div className="space-y-6">
      <section className="card">
        <div className="flex flex-wrap items-start justify-between gap-6">
          <div>
            <p className="label">Market lens</p>
            <h2 className="mt-2 text-2xl font-semibold text-ink">
              Snapshot a local market
            </h2>
            <p className="mt-2 text-sm text-slate-600">
              Choose a city/state pair to see average pricing and lease mix.
            </p>
          </div>
          <button className="btn-primary" onClick={handleSubmit}>
            {loading ? "Loading..." : "Run summary"}
          </button>
        </div>

        <div className="mt-6 grid gap-4 md:grid-cols-4">
          <div>
            <label className="label">City</label>
            <input
              className="input mt-2"
              value={city}
              onChange={(event) => setCity(event.target.value)}
              placeholder="Austin"
            />
          </div>
          <div>
            <label className="label">State</label>
            <input
              className="input mt-2"
              value={state}
              onChange={(event) => setState(event.target.value)}
              placeholder="TX"
            />
          </div>
          <div>
            <label className="label">Min sqft</label>
            <input
              className="input mt-2"
              value={minSqft}
              onChange={(event) => setMinSqft(event.target.value)}
              placeholder="5000"
            />
          </div>
          <div>
            <label className="label">Max sqft</label>
            <input
              className="input mt-2"
              value={maxSqft}
              onChange={(event) => setMaxSqft(event.target.value)}
              placeholder="20000"
            />
          </div>
        </div>

        {error ? <p className="mt-4 text-sm text-red-600">{error}</p> : null}
      </section>

      {summary ? (
        <section className="grid gap-4 lg:grid-cols-3">
          <StatCard
            label="Deals"
            value={summary.deal_count}
            hint={`${summary.city}, ${summary.state}`}
          />
          <StatCard
            label="Average rent"
            value={
              summary.avg_rent_psf
                ? `$${summary.avg_rent_psf.toFixed(2)} / SF`
                : "-"
            }
            hint="Calculated from normalized rent"
          />
          <div className="card">
            <p className="label">Lease mix</p>
            <div className="mt-4 space-y-3 text-sm text-slate-600">
              {Object.keys(breakdown).length ? (
                Object.entries(breakdown).map(([type, count]) => (
                  <div
                    key={type}
                    className="flex items-center justify-between rounded-xl bg-fog px-4 py-3"
                  >
                    <span className="font-semibold text-ink">{type}</span>
                    <span>{count}</span>
                  </div>
                ))
              ) : (
                <p>No lease mix available.</p>
              )}
            </div>
          </div>
        </section>
      ) : (
        <div className="card text-sm text-slate-500">
          Run a summary to view market insights.
        </div>
      )}
    </div>
  );
}
