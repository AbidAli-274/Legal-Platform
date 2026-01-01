import { DEAL_STAGES, LISTING_PAGE_STATUSES } from "./choices";

describe("choices", () => {
  it("labels values in sentence case", () => {
    expect(DEAL_STAGES[0]).toEqual({ value: "lead", label: "Lead" });
    expect(LISTING_PAGE_STATUSES[0]).toEqual({ value: "job-listed", label: "Job listed" });
  });

  it("lists every deal stage in pipeline order", () => {
    expect(DEAL_STAGES.map((s) => s.value)).toEqual([
      "lead", "qualified", "proposal", "negotiation", "won", "lost",
    ]);
  });
});
