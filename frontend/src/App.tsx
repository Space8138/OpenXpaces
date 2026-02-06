import { Routes, Route } from "react-router-dom";
import Layout from "./components/Layout";
import ImportPage from "./pages/ImportPage";
import DealsPage from "./pages/DealsPage";
import MarketSummaryPage from "./pages/MarketSummaryPage";

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<ImportPage />} />
        <Route path="/deals" element={<DealsPage />} />
        <Route path="/market" element={<MarketSummaryPage />} />
      </Routes>
    </Layout>
  );
}
