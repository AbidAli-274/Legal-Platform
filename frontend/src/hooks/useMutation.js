import { useCallback, useState } from "react";

import { useToast } from "../context/ToastContext";

/**
 * Wrap an async action with busy/error state and toast feedback.
 * ``run(...args)`` resolves to the result, or ``undefined`` if it failed.
 */
export function useMutation(action, { success } = {}) {
  const { notify } = useToast();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  const run = useCallback(
    async (...args) => {
      setBusy(true);
      setError(null);
      try {
        const result = await action(...args);
        if (success) notify(success);
        return result;
      } catch (caught) {
        setError(caught);
        notify(caught.message || "Something went wrong", "error");
        return undefined;
      } finally {
        setBusy(false);
      }
    },
    [action, success, notify],
  );

  return { run, busy, error };
}
