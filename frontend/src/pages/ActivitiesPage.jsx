import { useState } from "react";

import { activities, completeActivity } from "../api/crm";
import ResourceListPage from "../components/ResourceListPage";
import StatusBadge from "../components/StatusBadge";
import { useMutation } from "../hooks/useMutation";
import { ACTIVITY_KINDS } from "../lib/choices";
import { formatDateTime } from "../lib/format";
import ActivityFormModal from "./ActivityFormModal";

const COMPLETED_OPTIONS = [
  { value: "false", label: "Open" },
  { value: "true", label: "Completed" },
];

export default function ActivitiesPage() {
  const [editing, setEditing] = useState(null); // activity, "new" or null
  const [version, setVersion] = useState(0);
  const complete = useMutation((id) => completeActivity(id), { success: "Marked as done" });
  const refresh = () => setVersion((v) => v + 1);

  const columns = [
    { key: "kind", header: "Type", render: (row) => <StatusBadge status={row.kind} /> },
    { key: "subject", header: "Subject" },
    { key: "due_at", header: "Due", render: (row) => formatDateTime(row.due_at) },
    {
      key: "is_completed",
      header: "Status",
      render: (row) =>
        row.is_completed ? (
          <StatusBadge status="completed" />
        ) : (
          <button
            type="button"
            className="btn"
            onClick={async (event) => {
              event.stopPropagation();
              if (await complete.run(row.id)) refresh();
            }}
          >
            Mark done
          </button>
        ),
    },
  ];

  return (
    <>
      <ResourceListPage
        key={version}
        title="Activities"
        subtitle="Calls, emails, meetings, notes and tasks"
        resource={activities}
        columns={columns}
        filters={[
          { name: "kind", label: "Type", options: ACTIVITY_KINDS },
          { name: "completed", label: "State", options: COMPLETED_OPTIONS },
        ]}
        onRowClick={setEditing}
        actions={
          <button type="button" className="btn btn-primary" onClick={() => setEditing("new")}>
            New activity
          </button>
        }
        emptyTitle="No activities"
      />
      {editing && (
        <ActivityFormModal
          activity={editing === "new" ? null : editing}
          onClose={() => setEditing(null)}
          onSaved={() => {
            setEditing(null);
            refresh();
          }}
        />
      )}
    </>
  );
}
