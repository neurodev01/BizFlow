import { useEffect, useState } from "react";
import PeriodPicker from "../components/PeriodPicker";
import { getTransactions, getStatistics, downloadExport } from "../api";
import { money, dateTime } from "../format";

export default function TransactionsPage() {
  const [period, setPeriod] = useState({ year: String(new Date().getFullYear()), month: "" });
  const [rows, setRows] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let ignore = false;
    setLoading(true);
    setError("");
    Promise.all([
      getTransactions(period.year, period.month),
      getStatistics(period.year, period.month),
    ])
      .then(([data, statistics]) => {
        if (ignore) return;
        setRows(data);
        setStats(statistics);
      })
      .catch((e) => {
        if (ignore) return;
        setRows([]);
        setStats(null);
        setError(e.message);
      })
      .finally(() => {
        if (!ignore) setLoading(false);
      });
    return () => { ignore = true; };
  }, [period]);

  async function handleDownload() {
    try {
      await downloadExport(period.year, period.month);
    } catch (e) {
      setError(e.message);
    }
  }

  // Витрати считаем в копейках, чтобы не копить ошибки округления
  const expenseKop = rows
    .filter((t) => t.transaction_type === "expense")
    .reduce((sum, t) => sum + Math.round(t.amount * 100), 0);
  const hasData = stats !== null;

  return (
    <div>
      <div className="toolbar">
        <PeriodPicker period={period} onChange={setPeriod} />
        <div className="spacer" />
        <span className="status">{loading ? "Завантаження…" : ""}</span>
        <button className="btn" onClick={handleDownload} disabled={!period.year}>
          Завантажити Excel
        </button>
      </div>

      {error && <p className="error">{error}</p>}

      <div className={loading ? "dim" : ""}>
        <section className="stats">
          <div className="stat">
            <span className="stat-label">Дохід</span>
            <span className="stat-value income">{hasData ? money(stats.income) : "—"}</span>
          </div>
          <div className="stat">
            <span className="stat-label">Витрати</span>
            <span className="stat-value expense">{hasData ? money(expenseKop / 100) : "—"}</span>
          </div>
          <div className="stat">
            <span className="stat-label">Операцій</span>
            <span className="stat-value">{hasData ? rows.length : "—"}</span>
          </div>
        </section>

        {!loading && !error && rows.length === 0 && (
          <p className="muted">Немає транзакцій за цей період.</p>
        )}

        {rows.length > 0 && (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Дата</th>
                  <th>Опис</th>
                  <th>Контрагент</th>
                  <th className="num">Сума</th>
                  <th className="num">Залишок</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((t) => (
                  <tr key={t.id}>
                    <td className="date">{dateTime(t.date)}</td>
                    <td className="desc">{t.description ?? "—"}</td>
                    <td>{t.counterparty ?? "—"}</td>
                    <td className={`num ${t.transaction_type}`}>
                      {t.transaction_type === "income" ? "+" : "−"}
                      {money(t.amount)}
                    </td>
                    <td className="num">{money(t.balance)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}