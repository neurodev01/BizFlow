import { useState } from "react";
import ImportPage from "./pages/ImportPage";
import TransactionsPage from "./pages/TransactionsPage";
import Snow from "./components/Snow";

const TABS = [
  { id: "transactions", label: "Транзакції", Component: TransactionsPage },
  { id: "import", label: "Імпорт", Component: ImportPage },
];

export default function App() {
  const [tab, setTab] = useState("transactions");
  const [snow, setSnow] = useState(() => localStorage.getItem("snow") !== "off");
  const Current = TABS.find((t) => t.id === tab).Component;

  function toggleSnow() {
    const next = !snow;
    setSnow(next);
    localStorage.setItem("snow", next ? "on" : "off");
  }

  return (
    <>
      {snow && <Snow />}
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
            <button className="tab snow-toggle" onClick={toggleSnow}>
              {snow ? "Сніг: увімк." : "Сніг: вимк."}
            </button>
          </nav>
        </header>
        <main>
          <Current onDone={() => setTab("transactions")} />
        </main>
      </div>
    </>
  );
}