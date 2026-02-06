import type { ReactNode } from "react";
import { NavLink } from "react-router-dom";

const navItems = [
  { label: "Import", to: "/" },
  { label: "Deals Explorer", to: "/deals" },
  { label: "Market Summary", to: "/market" },
];

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <div className="app-shell">
      <header className="px-6 pb-8 pt-10">
        <div className="mx-auto flex w-full max-w-6xl flex-col gap-6">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="label">Commercial Real Estate</p>
              <h1 className="text-3xl font-semibold text-ink">
                Deal Intake & Explorer
              </h1>
            </div>
            <div className="badge">FastAPI - React - Postgres</div>
          </div>
          <nav className="flex flex-wrap gap-3">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  [
                    "btn-ghost",
                    isActive
                      ? "border-clay text-ink shadow-soft"
                      : "text-slate-600",
                  ].join(" ")
                }
                end={item.to === "/"}
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </div>
      </header>
      <main className="px-6 pb-16">
        <div className="mx-auto w-full max-w-6xl">{children}</div>
      </main>
    </div>
  );
}
