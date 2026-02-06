import { Deal } from "../api";

const leaseTypeStyles: Record<string, string> = {
  NNN: "bg-emerald-100 text-emerald-800",
  GROSS: "bg-indigo-100 text-indigo-800",
  MODIFIED: "bg-amber-100 text-amber-800",
  UNKNOWN: "bg-slate-100 text-slate-700",
};

export default function DealsTable({ items }: { items: Deal[] }) {
  if (!items.length) {
    return (
      <div className="card text-center text-sm text-slate-500">
        No deals match these filters yet.
      </div>
    );
  }

  return (
    <div className="card overflow-x-auto">
      <table className="min-w-full text-left text-sm">
        <thead className="border-b border-slate-200 text-xs uppercase tracking-[0.2em] text-slate-500">
          <tr>
            <th className="pb-3">Tenant</th>
            <th className="pb-3">Address</th>
            <th className="pb-3">Size</th>
            <th className="pb-3">Rent</th>
            <th className="pb-3">Lease</th>
            <th className="pb-3">Start Date</th>
            <th className="pb-3">Source</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {items.map((deal) => (
            <tr key={deal.id} className="text-slate-700">
              <td className="py-3 font-medium text-ink">{deal.tenant}</td>
              <td className="py-3">
                <div className="text-ink">{deal.street}</div>
                <div className="text-xs text-slate-500">
                  {deal.city}, {deal.state} {deal.zip ?? ""}
                </div>
              </td>
              <td className="py-3">{deal.size_sqft.toLocaleString()} sqft</td>
              <td className="py-3">${deal.rent_psf.toFixed(2)} / SF</td>
              <td className="py-3">
                <span
                  className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold ${leaseTypeStyles[deal.lease_type] ?? "bg-slate-100"}`}
                >
                  {deal.lease_type}
                </span>
              </td>
              <td className="py-3">
                {deal.lease_start_date
                  ? new Date(deal.lease_start_date).toLocaleDateString()
                  : "-"}
              </td>
              <td className="py-3">{deal.data_source ?? "-"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
