import DataTable from "./DataTable";
import ErrorMessage from "./ErrorMessage";
import FilterBar from "./FilterBar";
import PageHeader from "./PageHeader";
import Pagination from "./Pagination";
import SearchInput from "./SearchInput";
import SelectFilter from "./SelectFilter";
import Spinner from "./Spinner";
import { useListState } from "../hooks/useListState";
import { useResourceList } from "../hooks/useResourceList";

/**
 * A complete searchable, filterable, paginated list page for an admin resource.
 * ``filters`` is ``[{ name, label, options }]`` rendered as select filters.
 */
export default function ResourceListPage({
  title,
  subtitle,
  resource,
  columns,
  filters = [],
  searchPlaceholder,
  onRowClick,
  actions,
  emptyTitle,
}) {
  const list = useListState(Object.fromEntries(filters.map((f) => [f.name, ""])));
  const { rows, count, loading, error, reload } = useResourceList(resource, list.params);

  return (
    <>
      <PageHeader title={title} subtitle={subtitle} actions={actions} />
      <FilterBar>
        <SearchInput value={list.search} onChange={list.updateSearch} placeholder={searchPlaceholder || `Search ${title.toLowerCase()}…`} />
        {filters.map((filter) => (
          <SelectFilter
            key={filter.name}
            label={filter.label}
            value={list.filters[filter.name]}
            options={filter.options}
            onChange={(value) => list.updateFilter(filter.name, value)}
          />
        ))}
      </FilterBar>
      <ErrorMessage error={error} onRetry={reload} />
      {loading && !rows.length ? (
        <Spinner />
      ) : (
        <DataTable columns={columns} rows={rows} onRowClick={onRowClick} emptyTitle={emptyTitle} />
      )}
      <Pagination page={list.page} count={count} onChange={list.setPage} />
    </>
  );
}
