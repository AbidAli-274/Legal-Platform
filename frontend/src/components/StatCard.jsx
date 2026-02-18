export default function StatCard({ label, value, hint, tone }) {
  return (
    <div className={`card stat-card${tone ? ` stat-${tone}` : ""}`}>
      <div className="muted stat-label">{label}</div>
      <div className="stat-value">{value ?? "—"}</div>
      {hint && <div className="muted stat-hint">{hint}</div>}
    </div>
  );
}
