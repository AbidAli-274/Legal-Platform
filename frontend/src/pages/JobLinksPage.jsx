import { jobLinks } from "../api/jobs";
import ResourceListPage from "../components/ResourceListPage";
import StatusBadge from "../components/StatusBadge";
import { PROCESSING_STATUSES } from "../lib/choices";
import { formatDate } from "../lib/format";

const COLUMNS = [
  { key: "firm_name", header: "Firm" },
  { key: "job_url", header: "Job URL", render: (row) => <a href={row.job_url} target="_blank" rel="noreferrer">{row.job_url}</a> },
  { key: "status", header: "Status", render: (row) => <StatusBadge status={row.status} /> },
  { key: "created_at", header: "Found", render: (row) => formatDate(row.created_at) },
];

export default function JobLinksPage() {
  return (
    <ResourceListPage
      title="Job links"
      subtitle="Individual postings found on listing pages"
      resource={jobLinks}
      columns={COLUMNS}
      filters={[{ name: "status", label: "Status", options: PROCESSING_STATUSES }]}
      emptyTitle="No job links"
    />
  );
}
