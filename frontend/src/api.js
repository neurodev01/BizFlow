const BASE = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

function qs(params) {
  const p = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== "" && v != null) p.append(k, v);
  });
  const s = p.toString();
  return s ? `?${s}` : "";
}

async function request(path, options) {
  const res = await fetch(`${BASE}${path}`, options);
  if (!res.ok) {
    let message = `Помилка ${res.status}`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") message = body.detail;
      if (body.errors?.length) {
        message += ": " + body.errors.map((e) => e.field).join(", ");
      }
    } catch {
      // тело ответа не JSON, оставляем общее сообщение
    }
    throw new Error(message);
  }
  return res;
}

export async function importStatement(file, source = "mono") {
  const form = new FormData();
  form.append("file", file);
  const res = await request(`/imports${qs({ source })}`, { method: "POST", body: form });
  return res.json();
}

export async function getTransactions(year, month, transactionType) {
  const res = await request(
    `/transactions${qs({ year, month, transaction_type: transactionType })}`
  );
  return res.json();
}

export async function getStatistics(year, month) {
  const res = await request(`/statistics${qs({ year, month })}`);
  return res.json();
}

export async function downloadExport(year, month, transactionType) {
  const res = await request(
    `/transactions/export${qs({ year, month, transaction_type: transactionType })}`
  );
  const blob = await res.blob();
  const match = /filename="?([^";]+)"?/.exec(res.headers.get("Content-Disposition") || "");
  const filename = match ? match[1] : "transactions.xlsx";
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export async function setExclusion(id, toExclude, note) {
  const res = await request(`/transactions/${id}/exclusion`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ to_exclude: toExclude, note }),
  });
  return res.json();
}