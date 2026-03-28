import { useFetch } from "./useFetch";

/** Load a page of a DRF list endpoint. Returns ``rows``, ``count`` plus fetch state. */
export function useResourceList(resource, params) {
  const state = useFetch(() => resource.list(params), [resource, JSON.stringify(params)]);
  const data = state.data;
  return {
    ...state,
    rows: data?.results ?? (Array.isArray(data) ? data : []),
    count: data?.count ?? (Array.isArray(data) ? data.length : 0),
  };
}
