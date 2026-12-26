export const money = (v) =>
  v == null
    ? "—"
    : new Intl.NumberFormat("uk-UA", { style: "currency", currency: "UAH" }).format(v);

export const dateTime = (iso) =>
  new Date(iso).toLocaleString("uk-UA", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });