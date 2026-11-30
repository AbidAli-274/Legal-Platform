export function formatDate(value) {
  if (!value) return "—";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "—" : date.toLocaleDateString();
}

export function formatDateTime(value) {
  if (!value) return "—";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "—" : date.toLocaleString();
}

export function formatMoney(amount, currency = "USD") {
  const number = Number(amount);
  if (Number.isNaN(number)) return "—";
  return new Intl.NumberFormat(undefined, { style: "currency", currency }).format(number);
}

/** "in_progress" -> "In progress" */
export function humanize(value) {
  if (!value) return "";
  const text = String(value).replace(/[_-]+/g, " ").trim();
  return text.charAt(0).toUpperCase() + text.slice(1);
}
