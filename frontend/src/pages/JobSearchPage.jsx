import { useState } from "react";

import DataTable from "../components/DataTable";
import ErrorMessage from "../components/ErrorMessage";
import FilterBar from "../components/FilterBar";
import PageHeader from "../components/PageHeader";
import Pagination from "../components/Pagination";
import SearchInput from "../components/SearchInput";
import Spinner from "../components/Spinner";
import StatusBadge from "../components/StatusBadge";
import { useListState } from "../hooks/useListState";
import { useResourceList } from "../hooks/useResourceList";
import { jobDetails } from "../api/jobs";
import { formatDate } from "../lib/format";
import JobDetailModal from "./JobDetailModal";

const COLUMNS = [
  { key: "job_title", header: "Title" },
  { key: "firm_name", header: "Firm" },
  { key: "practice_area", header: "Practice area" },
  { key: "seniority_level", header: "Seniority" },
  { key: "city", header: "City" },
  { key: "status", header: "Status", render: (row) => <StatusBadge status={row.status} /> },
  { key: "created_at", header: "Found", render: (row) => formatDate(row.created_at) },
];

export default function JobSearchPage() {
  const list = useListState({ city: "", practice_area: "", ordering: "-created_at" });
  const [selected, setSelected] = useState(null);
  const { rows, count, loading, error, reload } = useResourceList(jobDetails, list.params);

  return (
    <>
      <PageHeader title="Job search" subtitle="Jobs analysed from law firm career pages" />
      <FilterBar>
        <SearchInput value={list.search} onChange={list.updateSearch} placeholder="Search jobs…" />
        <input
          className="input"
          aria-label="City"
          placeholder="City"
          value={list.filters.city}
          onChange={(event) => list.updateFilter("city", event.target.value)}
        />
        <input
          className="input"
          aria-label="Practice area"
          placeholder="Practice area"
          value={list.filters.practice_area}
          onChange={(event) => list.updateFilter("practice_area", event.target.value)}
        />
      </FilterBar>
      <ErrorMessage error={error} onRetry={reload} />
      {loading && !rows.length ? (
        <Spinner />
      ) : (
        <DataTable
          columns={COLUMNS}
          rows={rows}
          onRowClick={setSelected}
          emptyTitle="No jobs found"
          emptyText="Try a different search or clear the filters."
        />
      )}
      <Pagination page={list.page} count={count} onChange={list.setPage} />
      {selected && <JobDetailModal id={selected.id} onClose={() => setSelected(null)} />}
    </>
  );
}
