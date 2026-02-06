import type { ChangeEvent } from "react";
import { useState } from "react";
import { importDeals, ImportResult } from "../api";

export default function ImportPage() {
  const [rawText, setRawText] = useState("");
  const [result, setResult] = useState<ImportResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      setRawText(String(reader.result ?? ""));
    };
    reader.readAsText(file);
  };

  const handleImport = async () => {
    setError(null);
    setResult(null);
    setLoading(true);
    try {
      const parsed = JSON.parse(rawText);
      if (!Array.isArray(parsed)) {
        throw new Error("JSON payload must be an array of deal records.");
      }
      const data = await importDeals(parsed);
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Import failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
      <section className="card">
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="label">Step 1</p>
            <h2 className="mt-2 text-2xl font-semibold text-ink">
              Paste raw deal JSON
            </h2>
            <p className="mt-2 text-sm text-slate-600">
              The importer will normalize rent, size, lease types, and handle
              duplicates. Invalid rows are skipped with an error message.
            </p>
          </div>
          <label className="btn-ghost cursor-pointer">
            Upload JSON
            <input
              type="file"
              accept="application/json"
              className="hidden"
              onChange={handleFileChange}
            />
          </label>
        </div>

        <textarea
          className="input mt-6 min-h-[260px] font-mono text-xs"
          placeholder='[{"tenant":"Acme","address":"123 Main St, Austin, TX 78701","rent":"34/SF","size":"10,000"}]'
          value={rawText}
          onChange={(event) => setRawText(event.target.value)}
        />

        <div className="mt-4 flex flex-wrap items-center gap-3">
          <button
            className="btn-primary"
            onClick={handleImport}
            disabled={!rawText || loading}
          >
            {loading ? "Importing..." : "Run Import"}
          </button>
          {error ? <p className="text-sm text-red-600">{error}</p> : null}
        </div>
      </section>

      <section className="card">
        <p className="label">Step 2</p>
        <h2 className="mt-2 text-2xl font-semibold text-ink">
          Import results
        </h2>
        <p className="mt-2 text-sm text-slate-600">
          Review how many deals were stored and what was skipped.
        </p>

        {result ? (
          <div className="mt-6 space-y-4">
            <div className="flex items-center justify-between rounded-xl bg-fog px-4 py-3 text-sm">
              <span className="text-slate-600">Imported</span>
              <span className="text-lg font-semibold text-ink">
                {result.imported}
              </span>
            </div>
            <div className="flex items-center justify-between rounded-xl bg-fog px-4 py-3 text-sm">
              <span className="text-slate-600">Skipped</span>
              <span className="text-lg font-semibold text-ink">
                {result.skipped}
              </span>
            </div>
            <div>
              <p className="label">Row-level errors</p>
              {result.errors.length ? (
                <ul className="mt-3 max-h-48 space-y-2 overflow-auto text-xs text-slate-600">
                  {result.errors.map((item) => (
                    <li
                      key={`${item.index}-${item.message}`}
                      className="rounded-lg border border-slate-200 bg-white/80 px-3 py-2"
                    >
                      Row {item.index + 1}: {item.message}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="mt-3 text-sm text-slate-500">
                  No errors returned.
                </p>
              )}
            </div>
          </div>
        ) : (
          <p className="mt-6 text-sm text-slate-500">
            Import data to see results.
          </p>
        )}
      </section>
    </div>
  );
}
