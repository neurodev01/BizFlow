import { useState } from "react";
import { importStatement } from "../api";

export default function ImportPage() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    if (!file) return;
    setLoading(true);
    setResult(null);
    setError("");
    try {
      setResult(await importStatement(file));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="card">
      <p>Завантажте CSV-виписку з monobank.</p>
      <input type="file" accept=".csv" onChange={(e) => setFile(e.target.files[0] ?? null)} />
<button type="submit" className="btn" disabled={!file || loading}>        {loading ? "Завантаження..." : "Імпортувати"}
      </button>
      {result && (
        <p className="ok">
          Додано: {result.added_count}, дублікатів: {result.duplicate_count}
        </p>
      )}
      {error && <p className="error">{error}</p>}
    </form>
  );
}