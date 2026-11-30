import { Link } from "react-router-dom";

import { pipeline } from "../api/crm";
import { firms } from "../api/firms";
import { jobDetails, jobLinks } from "../api/jobs";
import ErrorMessage from "../components/ErrorMessage";
import PageHeader from "../components/PageHeader";
import StatCard from "../components/StatCard";
import { useFetch } from "../hooks/useFetch";
import { formatMoney } from "../lib/format";

/** Fetch only the total of a list endpoint. */
const total = (resource, params) => resource.list({ ...params, page_size: 1 }).then((data) => data.count);

export default function DashboardPage() {
  const stats = useFetch(
    () =>
      Promise.all([
        total(firms),
        total(jobDetails),
        total(jobLinks),
        total(jobLinks, { status: "pending" }),
        pipeline(),
      ]).then(([firmCount, jobs, links, pendingLinks, deals]) => ({ firmCount, jobs, links, pendingLinks, deals })),
    [],
  );
  const data = stats.data;

  return (
    <>
      <PageHeader title="Dashboard" subtitle="A snapshot of scraping and sales activity" />
      <ErrorMessage error={stats.error} onRetry={stats.reload} />
      <div className="stat-grid">
        <StatCard label="Firms" value={data?.firmCount} />
        <StatCard label="Analysed jobs" value={data?.jobs} />
        <StatCard label="Job links" value={data?.links} hint={data && `${data.pendingLinks} pending`} />
        <StatCard label="Open pipeline" value={data && formatMoney(data.deals.weighted_open_pipeline)} />
        <StatCard label="Won" value={data && formatMoney(data.deals.won_total)} tone="success" />
      </div>
      <div className="card">
        <h2>Quick links</h2>
        <div className="row">
          <Link className="btn" to="/jobs">Search jobs</Link>
          <Link className="btn" to="/crm/deals">Open the pipeline</Link>
          <Link className="btn" to="/services">Run services</Link>
        </div>
      </div>
    </>
  );
}
