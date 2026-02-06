import { useEffect, useMemo, useState } from "react";
import { fetchDeals, Deal, DealsResponse } from "../api";
import DealsTable from "../components/DealsTable";
import Pagination from "../components/Pagination";

type Filters = {
  city: string;
  state: string;
  minSqft: string;
  maxSqft: string;
  minRent: string;
  maxRent: string;
  leaseType: string;
  search: string;
  sortBy: "created" | "rent" | "size";
  sortDir: "asc" | "desc";
};

const initialFilters: Filters = {
  city: "",
  state: "",
  minSqft: "",
  maxSqft: "",
  minRent: "",
  maxRent: "",
  leaseType: "",
  search: "",
  sortBy: "created",
  sortDir: "desc",
};

export default function DealsPage() {
  const [filters, setFilters] = useState<Filters>(initialFilters);
  const [page, setPage] = useState(1);
  const [pageSize] = useState(15);
  const [data, setData] = useState<DealsResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const queryParams = useMemo(() => {
    const params = new URLSearchParams();
    if (filters.city) params.set("city", filters.city);
    if (filters.state) params.set("state", filters.state);
    if (filters.minSqft) params.set("min_sqft", filters.minSqft);
    if (filters.maxSqft) params.set("max_sqft", filters.maxSqft);
    if (filters.minRent) params.set("min_rent", filters.minRent);
    if (filters.maxRent) params.set("max_rent", filters.maxRent);
    if (filters.leaseType) params.set("lease_type", filters.leaseType);
    if (filters.search) params.set("search", filters.search);
    params.set("page", page.toString());
    params.set("page_size", pageSize.toString());
    params.set("sort_by", filters.sortBy);
    params.set("sort_dir", filters.sortDir);
    return params;
  }, [filters, page, pageSize]);

  useEffect(() => {
    let isActive = true;
    setLoading(true);
    setError(null);
    fetchDeals(queryParams)
      .then((response) => {
        if (!isActive) return;
        setData(response);
      })
      .catch((err) => {
        if (!isActive) return;
        setError(err instanceof Error ? err.message : "Failed to load deals.");
      })
      .finally(() => {
        if (isActive) {
          setLoading(false);
        }
      });
    return () => {
      isActive = false;
    };
  }, [queryParams]);

  const updateFilter = (key: keyof Filters, value: string) => {
    setPage(1);
    setFilters((prev) => ({ ...prev, [key]: value }));
  };

  const deals: Deal[] = data?.items ?? [];

  return (
    <div className="space-y-6">
      <section className="card">
        <div className="flex flex-wrap items-start justify-between gap-6">
          <div>
            <p className="label">Filters</p>
            <h2 className="mt-2 text-2xl font-semibold text-ink">
              Explore deals by market
            </h2>
            <p className="mt-2 text-sm text-slate-600">
              Combine filters to narrow the dataset. Results update instantly.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              className="btn-ghost"
              onClick={() => {
                setFilters(initialFilters);
                setPage(1);
              }}
            >
              Reset filters
            </button>
          </div>
        </div>

        <div className="mt-6 grid gap-4 md:grid-cols-3">
          <div>
            <label className="label">City</label>
            <input
              className="input mt-2"
              value={filters.city}
              onChange={(event) => updateFilter("city", event.target.value)}
              placeholder="Austin"
            />
          </div>
          <div>
            <label className="label">State</label>
            <input
              className="input mt-2"
              value={filters.state}
              onChange={(event) => updateFilter("state", event.target.value)}
              placeholder="TX"
            />
          </div>
          <div>
            <label className="label">Lease type</label>
            <select
              className="input mt-2"
              value={filters.leaseType}
              onChange={(event) => updateFilter("leaseType", event.target.value)}
            >
              <option value="">Any</option>
              <option value="NNN">NNN</option>
              <option value="GROSS">GROSS</option>
              <option value="MODIFIED">MODIFIED</option>
              <option value="UNKNOWN">UNKNOWN</option>
            </select>
          </div>
          <div>
            <label className="label">Min sqft</label>
            <input
              className="input mt-2"
              value={filters.minSqft}
              onChange={(event) => updateFilter("minSqft", event.target.value)}
              placeholder="1000"
            />
          </div>
          <div>
            <label className="label">Max sqft</label>
            <input
              className="input mt-2"
              value={filters.maxSqft}
              onChange={(event) => updateFilter("maxSqft", event.target.value)}
              placeholder="25000"
            />
          </div>
          <div>
            <label className="label">Search</label>
            <input
              className="input mt-2"
              value={filters.search}
              onChange={(event) => updateFilter("search", event.target.value)}
              placeholder="Tenant or address"
            />
          </div>
          <div>
            <label className="label">Min rent ($/SF)</label>
            <input
              className="input mt-2"
              value={filters.minRent}
              onChange={(event) => updateFilter("minRent", event.target.value)}
              placeholder="10"
            />
          </div>
          <div>
            <label className="label">Max rent ($/SF)</label>
            <input
              className="input mt-2"
              value={filters.maxRent}
              onChange={(event) => updateFilter("maxRent", event.target.value)}
              placeholder="60"
            />
          </div>
          <div>
            <label className="label">Sort</label>
            <div className="mt-2 grid grid-cols-2 gap-2">
              <select
                className="input"
                value={filters.sortBy}
                onChange={(event) =>
                  updateFilter("sortBy", event.target.value)
                }
              >
                <option value="created">Created</option>
                <option value="rent">Rent</option>
                <option value="size">Size</option>
              </select>
              <select
                className="input"
                value={filters.sortDir}
                onChange={(event) =>
                  updateFilter("sortDir", event.target.value)
                }
              >
                <option value="desc">Desc</option>
                <option value="asc">Asc</option>
              </select>
            </div>
          </div>
        </div>
      </section>

      <section className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="label">Results</p>
            <p className="text-sm text-slate-600">
              {data ? `${data.total} deals found` : "-"}
            </p>
          </div>
          {loading ? (
            <span className="text-sm text-slate-500">Loading...</span>
          ) : null}
          {error ? <span className="text-sm text-red-600">{error}</span> : null}
        </div>

        <DealsTable items={deals} />
        {data ? (
          <Pagination
            page={data.page}
            pageSize={data.page_size}
            total={data.total}
            onPageChange={setPage}
          />
        ) : null}
      </section>
    </div>
  );
}
