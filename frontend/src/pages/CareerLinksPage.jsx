import { careerLinks } from "../api/jobs";
import ResourceListPage from "../components/ResourceListPage";
import StatusBadge from "../components/StatusBadge";
import { PROCESSING_STATUSES } from "../lib/choices";
import { formatDate } from "../lib/format";

const COLUMNS = [
  { key: "firm_name", header: "Firm" },
  { key: "career_page_link", header: "Careers page", render: (row) => <a href={row.career_page_link} target="_blank" rel="noreferrer">{row.career_page_link}</a> },
  { key: "status", header: "Status", render: (row) => <StatusBadge status={row.status} /> },
  { key: "updated_at", header: "Updated", render: (row) => formatDate(row.updated_at) },
];

export default function CareerLinksPage() {
  return (
    <ResourceListPage
      title="Career links"
      subtitle="Careers pages found for each firm"
      resource={careerLinks}
      columns={COLUMNS}
      filters={[{ name: "status", label: "Status", options: PROCESSING_STATUSES }]}
      emptyTitle="No career links"
    />
  );
}
