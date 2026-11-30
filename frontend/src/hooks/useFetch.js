import { useCallback, useEffect, useRef, useState } from "react";

/**
 * Run an async ``loader`` and track its state.
 * Reloads when ``deps`` change; ``reload()`` forces a refresh.
 * Results from superseded calls are ignored.
 */
export function useFetch(loader, deps = []) {
  const [state, setState] = useState({ data: null, error: null, loading: true });
  const latest = useRef(0);

  const run = useCallback(() => {
    const id = ++latest.current;
    setState((previous) => ({ ...previous, loading: true, error: null }));
    loader()
      .then((data) => id === latest.current && setState({ data, error: null, loading: false }))
      .catch((error) => id === latest.current && setState({ data: null, error, loading: false }));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  useEffect(() => {
    run();
    return () => {
      latest.current++;
    };
  }, [run]);

  return { ...state, reload: run };
}
