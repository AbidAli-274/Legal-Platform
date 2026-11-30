import { DEAL_STAGES } from "../lib/choices";
import { formatMoney } from "../lib/format";

/** Deals grouped into one column per pipeline stage. Drag a card to move it. */
export default function DealBoard({ deals, onOpen, onMove }) {
  return (
    <div className="board">
      {DEAL_STAGES.map((stage) => {
        const cards = deals.filter((deal) => deal.stage === stage.value);
        return (
          <section
            key={stage.value}
            className="board-column"
            aria-label={stage.label}
            onDragOver={(event) => event.preventDefault()}
            onDrop={(event) => {
              const id = Number(event.dataTransfer.getData("text/plain"));
              const deal = deals.find((d) => d.id === id);
              if (deal && deal.stage !== stage.value) onMove(deal, stage.value);
            }}
          >
            <h3>
              {stage.label} <span className="muted">({cards.length})</span>
            </h3>
            {cards.map((deal) => (
              <article
                key={deal.id}
                className="card board-card"
                draggable
                onDragStart={(event) => event.dataTransfer.setData("text/plain", String(deal.id))}
                onClick={() => onOpen(deal)}
              >
                <strong>{deal.title}</strong>
                <div className="muted">{deal.company_name}</div>
                <div>{formatMoney(deal.amount, deal.currency)}</div>
              </article>
            ))}
          </section>
        );
      })}
    </div>
  );
}
