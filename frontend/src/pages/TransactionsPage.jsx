import { Fragment, useEffect, useState } from "react";
import PeriodPicker from "../components/PeriodPicker";
import { getTransactions, getStatistics, downloadExport, setExclusion } from "../api";
import { money, dateTime } from "../format";

const VIEWS = [
  { id: "", label: "Усе" },
  { id: "income", label: "Тільки дохід" },
  { id: "expense", label: "Тільки витрати" },
];

export default function TransactionsPage() {
  const [period, setPeriod] = useState({ year: String(new Date().getFullYear()), month: "" });
  const [view, setView] = useState("");
  const [rows, setRows] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [reload, setReload] = useState(0);
  const [editing, setEditing] = useState(null);

  useEffect(() => {
    let ignore = false;
    setLoading(true);
    setError("");
    Promise.all([
      getTransactions(period.year, period.month, view),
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
  }, [period, view, reload]);

  async function handleDownload() {
    try {
      await downloadExport(period.year, period.month, view);
    } catch (e) {
      setError(e.message);
    }
  }

  function toggleEditor(t) {
    if (editing?.id === t.id) {
      setEditing(null);
    } else {
      setEditing({ id: t.id, to_exclude: true, note: t.note ?? "" });
    }
  }

  async function saveEditor() {
    try {
      await setExclusion(editing.id, editing.to_exclude, editing.note.trim() || null);
      setEditing(null);
      setReload((n) => n + 1);
    } catch (e) {
      setError(e.message);
    }
  }

  const showIncome = view !== "expense";
  const showExpense = view !== "income";
  const hasData = stats !== null;
  const countedRows = rows.filter((t) => !t.to_exclude).length;

  return (
    <div>
      <div className="toolbar">
        <PeriodPicker period={period} onChange={setPeriod} />
        <div className="field">
          <span className="field-label">Показувати</span>
          <div className="seg">
            {VIEWS.map((v) => (
              <button
                key={v.id}
                className={view === v.id ? "on" : ""}
                onClick={() => setView(v.id)}
              >
                {v.label}
              </button>
            ))}
          </div>
        </div>
        <div className="spacer" />
        <span className="status">{loading ? "Завантаження…" : ""}</span>
        <button className="btn" onClick={handleDownload}>
          Завантажити Excel
        </button>
      </div>

      {error && <p className="error">{error}</p>}

      <div className={loading ? "dim" : ""}>
        <section className="stats">
          {showIncome && (
            <div className="stat">
              <span className="stat-label">Дохід</span>
              <span className="stat-value income">{hasData ? money(stats.income) : "—"}</span>
            </div>
          )}
          {showExpense && (
            <div className="stat">
              <span className="stat-label">Витрати</span>
              <span className="stat-value expense">{hasData ? money(stats.expense) : "—"}</span>
            </div>
          )}
          <div className="stat">
            <span className="stat-label">Операцій</span>
            <span className="stat-value">{hasData ? countedRows : "—"}</span>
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
                  <th className="act"></th>
                </tr>
              </thead>
              <tbody>
                {rows.map((t) => {
                  const excluded = Boolean(t.to_exclude);
                  const isEditing = editing?.id === t.id;
                  return (
                    <Fragment key={t.id}>
                      <tr className={excluded ? "excluded has-note" : ""}>
                        <td className="date">{dateTime(t.date)}</td>
                        <td className="desc">{t.description ?? "—"}</td>
                        <td className="cp">{t.counterparty ?? "—"}</td>
                        <td className={`num ${t.transaction_type}`}>
                          {t.transaction_type === "income" ? "+" : "−"}
                          {money(t.amount)}
                        </td>
                        <td className="num">{money(t.balance)}</td>
                        <td className="act">
                          <button className="row-btn" onClick={() => toggleEditor(t)}>
                            {excluded ? "Змінити" : "Не враховувати"}
                          </button>
                        </td>
                      </tr>

                      {excluded && (
                        <tr className="excluded note-row">
                          <td colSpan={6}>
                            <span className="badge">Не враховано</span>
                            {t.note ?? ""}
                          </td>
                        </tr>
                      )}

                      {isEditing && (
                        <tr className="editor">
                          <td colSpan={6}>
                            <div className="editor-box">
                              <label className="check">
                                <input
                                  type="checkbox"
                                  checked={editing.to_exclude}
                                  onChange={(e) =>
                                    setEditing({ ...editing, to_exclude: e.target.checked })
                                  }
                                />
                                Не враховувати в доході та статистиці
                              </label>
                              <textarea
                                rows={2}
                                placeholder="Примітка, наприклад: помилковий переказ, повернено 16.12"
                                value={editing.note}
                                onChange={(e) => setEditing({ ...editing, note: e.target.value })}
                              />
                              <p className="hint">
                                Якщо повернення відбулося в іншому кварталі, дохід залишається.
                              </p>
                              <div className="actions">
                                <button className="btn" onClick={saveEditor}>Зберегти</button>
                                <button className="btn" onClick={() => setEditing(null)}>Скасувати</button>
                              </div>
                            </div>
                          </td>
                        </tr>
                      )}
                    </Fragment>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}