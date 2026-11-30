import { useId } from "react";

/** A labelled control. Pass ``as="select"`` with ``options`` or ``as="textarea"``. */
export default function FormField({ label, error, as = "input", options = [], ...props }) {
  const id = useId();
  const common = { id, "aria-invalid": error ? "true" : undefined, ...props };
  let control;
  if (as === "select") {
    control = (
      <select className="select" {...common}>
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    );
  } else if (as === "textarea") {
    control = <textarea className="textarea" rows={4} {...common} />;
  } else {
    control = <input className="input" {...common} />;
  }
  return (
    <div className="form-field">
      <label htmlFor={id}>{label}</label>
      {control}
      {error && <span className="field-error">{error}</span>}
    </div>
  );
}
