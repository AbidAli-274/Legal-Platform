import { useCallback, useMemo, useState } from "react";

import { useDebounce } from "./useDebounce";

/** Search, filters and page number for a paginated list, with a debounced search. */
export function useListState(initialFilters = {}) {
  const [search, setSearch] = useState("");
  const [filters, setFilters] = useState(initialFilters);
  const [page, setPage] = useState(1);
  const debouncedSearch = useDebounce(search);

  const updateSearch = useCallback((value) => {
    setSearch(value);
    setPage(1);
  }, []);

  const updateFilter = useCallback((name, value) => {
    setFilters((previous) => ({ ...previous, [name]: value }));
    setPage(1);
  }, []);

  const params = useMemo(
    () => ({ ...filters, search: debouncedSearch, page }),
    [filters, debouncedSearch, page],
  );

  return { search, updateSearch, filters, updateFilter, page, setPage, params };
}
