const API_BASE =
  (import.meta.env.VITE_API_BASE_URL as string | undefined) ??
  "http://localhost:8000";

export type ImportResult = {
  imported: number;
  skipped: number;
  errors: { index: number; message: string }[];
};

export type Deal = {
  id: number;
  tenant: string;
  street: string;
  city: string;
  state: string;
  zip?: string | null;
  size_sqft: number;
  rent_psf: number;
  lease_type: string;
  lease_start_date?: string | null;
  lease_term_months?: number | null;
  data_source?: string | null;
  created_at: string;
};

export type DealsResponse = {
  items: Deal[];
  total: number;
  page: number;
  page_size: number;
};

export type MarketSummary = {
  city: string;
  state: string;
  deal_count: number;
  avg_rent_psf: number | null;
  lease_type_breakdown: Record<string, number>;
};

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed: ${response.status}`);
  }

  return (await response.json()) as T;
}

export async function importDeals(payload: unknown[]): Promise<ImportResult> {
  return request<ImportResult>("/deals/import", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function fetchDeals(params: URLSearchParams): Promise<DealsResponse> {
  return request<DealsResponse>(`/deals?${params.toString()}`);
}

export async function fetchMarketSummary(
  params: URLSearchParams
): Promise<MarketSummary> {
  return request<MarketSummary>(`/analytics/market-summary?${params.toString()}`);
}
