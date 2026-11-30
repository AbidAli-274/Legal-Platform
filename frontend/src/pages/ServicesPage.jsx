import { useState } from "react";

import { cleanupStatus, health, triggerCleanup, triggerWeekly, weeklyStatus } from "../api/services";
import ConfirmDialog from "../components/ConfirmDialog";
import ErrorMessage from "../components/ErrorMessage";
import PageHeader from "../components/PageHeader";
import Spinner from "../components/Spinner";
import StatCard from "../components/StatCard";
import StatusBadge from "../components/StatusBadge";
import { useFetch } from "../hooks/useFetch";
import { useMutation } from "../hooks/useMutation";

function StatusCard({ title, state, children }) {
  return (
    <div className="card">
      <h2>{title}</h2>
      <ErrorMessage error={state.error} onRetry={state.reload} />
      {state.loading && !state.data ? <Spinner /> : <pre className="json">{JSON.stringify(state.data?.data ?? state.data, null, 2)}</pre>}
      {children}
    </div>
  );
}

export default function ServicesPage() {
  const [pending, setPending] = useState(null); // "weekly" | "cleanup" | null
  const status = useFetch(health, []);
  const weekly = useFetch(weeklyStatus, []);
  const cleanup = useFetch(cleanupStatus, []);
  const trigger = useMutation((kind) => (kind === "weekly" ? triggerWeekly() : triggerCleanup()), {
    success: "Task queued",
  });

  async function confirm() {
    const kind = pending;
    setPending(null);
    if (await trigger.run(kind)) (kind === "weekly" ? weekly : cleanup).reload();
  }

  return (
    <>
      <PageHeader title="Services" subtitle="Scheduled scraping and cleanup tasks" />
      <div className="stat-grid">
        <StatCard
          label="API health"
          value={status.data ? <StatusBadge status={status.data.status === "ok" ? "success" : "error"} /> : "…"}
          hint={status.data && `Database: ${status.data.database}`}
        />
      </div>
      <div className="two-col">
        <StatusCard title="Weekly services" state={weekly}>
          <button type="button" className="btn btn-primary" onClick={() => setPending("weekly")}>
            Run now
          </button>
        </StatusCard>
        <StatusCard title="Data cleanup" state={cleanup}>
          <button type="button" className="btn btn-danger" onClick={() => setPending("cleanup")}>
            Run cleanup now
          </button>
        </StatusCard>
      </div>
      {pending && (
        <ConfirmDialog
          title={pending === "weekly" ? "Run weekly services" : "Run cleanup"}
          message={
            pending === "weekly"
              ? "This starts a full scrape of all pending listing pages."
              : "This permanently deletes job data older than the retention period."
          }
          confirmLabel="Run"
          busy={trigger.busy}
          onConfirm={confirm}
          onCancel={() => setPending(null)}
        />
      )}
    </>
  );
}
