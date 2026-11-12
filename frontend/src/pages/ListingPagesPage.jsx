import { jobListingPages } from "../api/jobs";
import ResourceListPage from "../components/ResourceListPage";
import StatusBadge from "../components/StatusBadge";
import { LISTING_PAGE_STATUSES, PROCESSING_STATUSES } from "../lib/choices";
import { formatDate } from "../lib/format";

const COLUMNS = [
  { key: "firm_name", header: "Firm" },
  { key: "job_listing_page_link", header: "Listing page", render: (row) => <a href={row.job_listing_page_link} target="_blank" rel="noreferrer">{row.job_listing_page_link}</a> },
  { key: "status", header: "Page status", render: (row) => <StatusBadge status={row.status} /> },
  { key: "processing_status", header: "Processing", render: (row) => <StatusBadge status={row.processing_status} /> },
  { key: "updated_at", header: "Updated", render: (row) => formatDate(row.updated_at) },
];

export default function ListingPagesPage() {
  return (
    <ResourceListPage
      title="Listing pages"
      subtitle="Pages that list a firm's open positions"
      resource={jobListingPages}
      columns={COLUMNS}
      filters={[
        { name: "status", label: "Page status", options: LISTING_PAGE_STATUSES },
        { name: "processing_status", label: "Processing", options: PROCESSING_STATUSES },
      ]}
      emptyTitle="No listing pages"
    />
  );
}
