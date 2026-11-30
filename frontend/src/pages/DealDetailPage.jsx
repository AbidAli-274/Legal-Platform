import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { deals, moveDeal } from "../api/crm";
import ConfirmDialog from "../components/ConfirmDialog";
import DetailList from "../components/DetailList";
import ErrorMessage from "../components/ErrorMessage";
import FormField from "../components/FormField";
import PageHeader from "../components/PageHeader";
import Spinner from "../components/Spinner";
import StatusBadge from "../components/StatusBadge";
import { useFetch } from "../hooks/useFetch";
import { useMutation } from "../hooks/useMutation";
import { DEAL_STAGES } from "../lib/choices";
import { formatDate, formatDateTime, formatMoney } from "../lib/format";
import DealFormModal from "./DealFormModal";

export default function DealDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [editing, setEditing] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [stage, setStage] = useState("");
  const [note, setNote] = useState("");
  const deal = useFetch(() => deals.get(id), [id]);
  const move = useMutation((target, text) => moveDeal(id, target, text), { success: "Deal moved" });
  const remove = useMutation(() => deals.remove(id), { success: "Deal deleted" });

  if (deal.loading && !deal.data) return <Spinner />;
  if (deal.error) return <ErrorMessage error={deal.error} onRetry={deal.reload} />;
  const data = deal.data;

  async function submitMove(event) {
    event.preventDefault();
    if (!stage) return;
    if (await move.run(stage, note)) {
      setStage("");
      setNote("");
      deal.reload();
    }
  }

  async function confirmDelete() {
    await remove.run();
    navigate("/crm/deals");
  }

  return (
    <>
      <PageHeader
        title={data.title}
        subtitle={data.company_name}
        actions={
          <>
            <Link className="btn" to="/crm/deals">Back</Link>
            <button type="button" className="btn" onClick={() => setEditing(true)}>Edit</button>
            <button type="button" className="btn btn-danger" onClick={() => setConfirming(true)}>Delete</button>
          </>
        }
      />
      <div className="card">
        <DetailList
          items={[
            ["Stage", <StatusBadge key="s" status={data.stage} />],
            ["Amount", formatMoney(data.amount, data.currency)],
            ["Probability", `${data.probability}%`],
            ["Weighted value", formatMoney(data.weighted_amount, data.currency)],
            ["Expected close", formatDate(data.expected_close_date)],
            ["Closed", formatDateTime(data.closed_at)],
          ]}
        />
      </div>

      <h2>Move stage</h2>
      <form className="card row" onSubmit={submitMove}>
        <FormField
          label="New stage"
          as="select"
          value={stage}
          onChange={(event) => setStage(event.target.value)}
          options={[{ value: "", label: "Choose…" }, ...DEAL_STAGES.filter((s) => s.value !== data.stage)]}
        />
        <FormField label="Note" value={note} onChange={(event) => setNote(event.target.value)} />
        <button type="submit" className="btn btn-primary" disabled={!stage || move.busy}>
          Move
        </button>
      </form>

      <h2>History</h2>
      {data.stage_changes.length === 0 ? (
        <p className="muted">No stage changes yet.</p>
      ) : (
        <ul className="history">
          {data.stage_changes.map((change) => (
            <li key={change.id}>
              <StatusBadge status={change.from_stage} /> → <StatusBadge status={change.to_stage} />{" "}
              <span className="muted">
                {formatDateTime(change.changed_at)}
                {change.changed_by_email && ` · ${change.changed_by_email}`}
              </span>
              {change.note && <div>{change.note}</div>}
            </li>
          ))}
        </ul>
      )}

      {editing && (
        <DealFormModal
          deal={data}
          onClose={() => setEditing(false)}
          onSaved={() => {
            setEditing(false);
            deal.reload();
          }}
        />
      )}
      {confirming && (
        <ConfirmDialog
          title="Delete deal"
          message={`Delete ${data.title}?`}
          busy={remove.busy}
          onConfirm={confirmDelete}
          onCancel={() => setConfirming(false)}
        />
      )}
    </>
  );
}
