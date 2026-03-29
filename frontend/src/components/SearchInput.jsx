export default function SearchInput({ value, onChange, placeholder = "Search…" }) {
  return (
    <input
      type="search"
      className="input search-input"
      value={value}
      placeholder={placeholder}
      aria-label={placeholder}
      onChange={(event) => onChange(event.target.value)}
    />
  );
}
