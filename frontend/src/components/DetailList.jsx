/** Label/value pairs. ``items`` is ``[[label, value], ...]``; empty values show a dash. */
export default function DetailList({ items }) {
  return (
    <dl className="detail-list">
      {items.map(([label, value]) => (
        <div key={label} className="detail-item">
          <dt className="muted">{label}</dt>
          <dd>{value === undefined || value === null || value === "" ? "—" : value}</dd>
        </div>
      ))}
    </dl>
  );
}
