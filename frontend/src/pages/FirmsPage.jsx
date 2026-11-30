import { useNavigate } from "react-router-dom";

import { firms } from "../api/firms";
import ResourceListPage from "../components/ResourceListPage";
import StatusBadge from "../components/StatusBadge";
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
  return (
    <ResourceListPage
      title="Firms"
      subtitle="Law firms being scraped"
      resource={firms}
      columns={COLUMNS}
      filters={[{ name: "status", label: "Status", options: FIRM_STATUSES }]}
      onRowClick={(row) => navigate(`/firms/${row.id}`)}
      emptyTitle="No firms yet"
    />
  );
}
