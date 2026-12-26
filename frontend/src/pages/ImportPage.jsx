import { useRef, useState } from "react";
import { importStatement } from "../api";

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes} Б`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} КБ`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} МБ`;
}

export default function ImportPage({ onDone }) {
  const inputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  function pickFile(f) {
    if (!f) return;
    setResult(null);
    if (!f.name.toLowerCase().endsWith(".csv")) {
      setFile(null);
      setError("Потрібен файл у форматі .csv");
      return;
    }
    setError("");
    setFile(f);
  }

  function handleDrop(e) {
    e.preventDefault();
    setDragging(false);
    pickFile(e.dataTransfer.files[0]);
  }

  async function handleImport() {
    if (!file) return;
    setLoading(true);
    setResult(null);
    setError("");
    try {
      setResult(await importStatement(file));
      setFile(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="import">
      <div className="import-head">
        <h2>Імпорт виписки</h2>
        <p>
          Завантажте CSV-експорт з monobank. Повторне завантаження того самого
          файлу безпечне: дублікати пропускаються.
        </p>
      </div>

      <input
        ref={inputRef}
        type="file"
        accept=".csv"
        hidden
        onChange={(e) => {
          pickFile(e.target.files[0]);
          e.target.value = "";
        }}
      />

      <div
        className={`dropzone ${dragging ? "drag" : ""} ${file ? "has-file" : ""}`}
        role="button"
        tabIndex={0}
        onClick={() => inputRef.current.click()}
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            inputRef.current.click();
          }
        }}
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
      >
        {file ? (
          <>
            <span className="dz-title">{file.name}</span>
            <span className="dz-sub">{formatSize(file.size)} · натисніть, щоб обрати інший</span>
          </>
        ) : (
          <>
            <span className="dz-title">Перетягніть CSV-файл сюди</span>
            <span className="dz-sub">або натисніть, щоб обрати файл</span>
          </>
        )}
      </div>

      <button className="btn primary" onClick={handleImport} disabled={!file || loading}>
        {loading ? "Імпортуємо…" : "Імпортувати"}
      </button>

      {error && <p className="error">{error}</p>}

      {result && (
        <div className="result">
          <div className="result-nums">
            <div>
              <span className="stat-label">Додано</span>
              <span className="stat-value income">{result.added_count}</span>
            </div>
            <div>
              <span className="stat-label">Дублікатів</span>
              <span className="stat-value">{result.duplicate_count}</span>
            </div>
          </div>
          <button className="btn" onClick={onDone}>Перейти до транзакцій</button>
        </div>
      )}
    </div>
  );
}