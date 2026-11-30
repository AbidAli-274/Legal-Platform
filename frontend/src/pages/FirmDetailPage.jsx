import { useState } from "react";
import { Link, useParams } from "react-router-dom";

import { firms } from "../api/firms";
import { jobLinks } from "../api/jobs";
import DataTable from "../components/DataTable";
import DetailList from "../components/DetailList";
import ErrorMessage from "../components/ErrorMessage";
import PageHeader from "../components/PageHeader";
import Spinner from "../components/Spinner";
import StatusBadge from "../components/StatusBadge";
import Tabs from "../components/Tabs";
import { useFetch } from "../hooks/useFetch";
import { formatDateTime } from "../lib/format";

const TABS = [
  { id: "overview", label: "Overview" },
  { id: "links", label: "Job links" },
];

const LINK_COLUMNS = [
  { key: "job_url", header: "URL", render: (row) => <a href={row.job_url} target="_blank" rel="noreferrer">{row.job_url}</a> },
  { key: "status", header: "Status", render: (row) => <StatusBadge status={row.status} /> },
];

export default function FirmDetailPage() {
  const { id } = useParams();
  const [tab, setTab] = useState("overview");
  const firm = useFetch(() => firms.get(id), [id]);
  const links = useFetch(() => (tab === "links" ? jobLinks.list({ firm: id }) : Promise.resolve(null)), [id, tab]);

  if (firm.loading && !firm.data) return <Spinner />;
  if (firm.error) return <ErrorMessage error={firm.error} onRetry={firm.reload} />;
  const data = firm.data;
  const progress = data.job_listing_progress;

  return (
    <>
      <PageHeader
        title={data.name}
        subtitle={data.domain}
        actions={<Link className="btn" to="/firms">Back to firms</Link>}
      />
      <Tabs tabs={TABS} active={tab} onChange={setTab} />
      {tab === "overview" && (
        <div className="card">
          <DetailList
            items={[
              ["Status", <StatusBadge key="s" status={data.status} />],
              ["Sources", data.sources_count],
              ["Cookie banner records", data.cookie_banner_records_count],
              ["Job links", progress?.total_links],
              ["Processed", progress?.processed_links],
              ["Completed", progress?.completed_links],
              ["Added", formatDateTime(data.created_at)],
              ["Updated", formatDateTime(data.updated_at)],
            ]}
          />
        </div>
      )}
      {tab === "links" && (
        <>
          <ErrorMessage error={links.error} onRetry={links.reload} />
          {links.loading ? (
            <Spinner />
          ) : (
            <DataTable columns={LINK_COLUMNS} rows={links.data?.results} emptyTitle="No job links for this firm" />
          )}
        </>
      )}
    </>
  );
}
