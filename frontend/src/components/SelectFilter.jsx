export default function SelectFilter({ label, value, options, onChange }) {
  return (
    <label className="select-filter">
      <span className="muted">{label}</span>
      <select className="select" value={value ?? ""} onChange={(event) => onChange(event.target.value)}>
        <option value="">All</option>
        {options.map((option) => {
          const item = typeof option === "string" ? { value: option, label: option } : option;
          return (
            <option key={item.value} value={item.value}>
              {item.label}
            </option>
          );
        })}
      </select>
    </label>
  );
}
