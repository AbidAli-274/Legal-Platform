import { useCallback, useState } from "react";

/** Minimal controlled-form state: ``values``, ``bind(name)`` props and ``reset``. */
export function useForm(initial) {
  const [values, setValues] = useState(initial);

  const set = useCallback((name, value) => setValues((prev) => ({ ...prev, [name]: value })), []);
  const bind = useCallback(
    (name) => ({
      name,
      value: values[name] ?? "",
      onChange: (event) => set(name, event.target.value),
    }),
    [values, set],
  );
  const reset = useCallback(() => setValues(initial), [initial]);

  return { values, set, bind, reset };
}
