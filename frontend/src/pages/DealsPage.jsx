import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { deals, moveDeal, pipeline } from "../api/crm";
import ErrorMessage from "../components/ErrorMessage";
import PageHeader from "../components/PageHeader";
import Spinner from "../components/Spinner";
import StatCard from "../components/StatCard";
import { useFetch } from "../hooks/useFetch";
import { useMutation } from "../hooks/useMutation";
import { formatMoney } from "../lib/format";
import DealBoard from "./DealBoard";
import DealFormModal from "./DealFormModal";

export default function DealsPage() {
  const navigate = useNavigate();
  const [creating, setCreating] = useState(false);
  const list = useFetch(() => deals.list({ page_size: 100 }), []);
  const summary = useFetch(() => pipeline(), []);
  const move = useMutation((deal, stage) => moveDeal(deal.id, stage), { success: "Deal moved" });

  async function onMove(deal, stage) {
    const result = await move.run(deal, stage);
    if (result) {
      list.reload();
      summary.reload();
    }
  }

  return (
    <>
      <PageHeader
        title="Deals"
        subtitle="Drag a card to another column to move it through the pipeline"
        actions={
          <button type="button" className="btn btn-primary" onClick={() => setCreating(true)}>
            New deal
          </button>
        }
      />
      {summary.data && (
        <div className="stat-grid">
          <StatCard label="Weighted open pipeline" value={formatMoney(summary.data.weighted_open_pipeline)} />
          <StatCard label="Won" value={formatMoney(summary.data.won_total)} tone="success" />
        </div>
      )}
      <ErrorMessage error={list.error} onRetry={list.reload} />
      {list.loading && !list.data ? (
        <Spinner />
      ) : (
        <DealBoard deals={list.data?.results ?? []} onOpen={(deal) => navigate(`/crm/deals/${deal.id}`)} onMove={onMove} />
      )}
      {creating && (
        <DealFormModal
          onClose={() => setCreating(false)}
          onSaved={() => {
            setCreating(false);
            list.reload();
            summary.reload();
          }}
        />
      )}
    </>
  );
}
