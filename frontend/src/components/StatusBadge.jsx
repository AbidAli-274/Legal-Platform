import { humanize } from "../lib/format";

const TONES = {
  completed: "success",
  success: "success",
  cleared: "success",
  won: "success",
  failed: "danger",
  error: "danger",
  flagged: "danger",
  lost: "danger",
  in_progress: "info",
  processing: "info",
  visited: "info",
  qualified: "info",
  proposal: "info",
  negotiation: "warning",
  warning: "warning",
  skipped: "warning",
};

export function toneFor(status) {
  return TONES[String(status || "").toLowerCase().replace(/-/g, "_")] || "neutral";
}

export default function StatusBadge({ status }) {
  if (!status) return <span className="muted">—</span>;
  return <span className={`badge badge-${toneFor(status)}`}>{humanize(status)}</span>;
}
