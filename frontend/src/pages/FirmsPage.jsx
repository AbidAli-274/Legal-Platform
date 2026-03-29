import { useNavigate } from "react-router-dom";

import { firms } from "../api/firms";
import DataTable from "../components/DataTable";
import ErrorMessage from "../components/ErrorMessage";
import FilterBar from "../components/FilterBar";
import PageHeader from "../components/PageHeader";
import Pagination from "../components/Pagination";
import SearchInput from "../components/SearchInput";
import SelectFilter from "../components/SelectFilter";
import Spinner from "../components/Spinner";
import StatusBadge from "../components/StatusBadge";
import { useListState } from "../hooks/useListState";
import { useResourceList } from "../hooks/useResourceList";
import { FIRM_STATUSES } from "../lib/choices";
import { formatDate } from "../lib/format";

const COLUMNS = [
  { key: "name", header: "Firm" },
  { key: "domain", header: "Domain" },
  { key: "status", header: "Status", render: (row) => <StatusBadge status={row.status} /> },
  {
    key: "job_listing_progress",
    header: "Job progress",
    render: (row) => {
      const p = row.job_listing_progress;
      return p ? `${p.processed_links}/${p.total_links} (${Math.round(p.progress_percentage)}%)` : "—";
    },
  },
  { key: "created_at", header: "Added", render: (row) => formatDate(row.created_at) },
];

export default function FirmsPage() {
  const navigate = useNavigate();
  const list = useListState({ status: "" });
  const { rows, count, loading, error, reload } = useResourceList(firms, list.params);

  return (
    <>
      <PageHeader title="Firms" subtitle="Law firms being scraped" />
      <FilterBar>
        <SearchInput value={list.search} onChange={list.updateSearch} placeholder="Search firms…" />
        <SelectFilter
          label="Status"
          value={list.filters.status}
          options={FIRM_STATUSES}
          onChange={(value) => list.updateFilter("status", value)}
        />
      </FilterBar>
      <ErrorMessage error={error} onRetry={reload} />
      {loading && !rows.length ? (
        <Spinner />
      ) : (
        <DataTable
          columns={COLUMNS}
          rows={rows}
          onRowClick={(row) => navigate(`/firms/${row.id}`)}
          emptyTitle="No firms yet"
        />
      )}
      <Pagination page={list.page} count={count} onChange={list.setPage} />
    </>
  );
}
