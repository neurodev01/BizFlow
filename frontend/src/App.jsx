import { useState } from "react";
import ImportPage from "./pages/ImportPage";
import TransactionsPage from "./pages/TransactionsPage";

const TABS = [
  { id: "transactions", label: "Транзакції", Component: TransactionsPage },
  { id: "import", label: "Імпорт", Component: ImportPage },
];

export default function App() {
  const [tab, setTab] = useState("transactions");
  const Current = TABS.find((t) => t.id === tab).Component;

  return (
    <div className="app">
      <header>
        <h1 className="brand">Biz<span>Flow</span></h1>
        <nav>
          {TABS.map((t) => (
            <button
              key={t.id}
              className={`tab ${t.id === tab ? "active" : ""}`}
              onClick={() => setTab(t.id)}
            >
              {t.label}
            </button>
          ))}
        </nav>
      </header>
      <main>
        <Current />
      </main>
    </div>
  );
}