import { formatDate, formatMoney, humanize } from "./format";

describe("format helpers", () => {
  it("humanizes snake and kebab case", () => {
    expect(humanize("in_progress")).toBe("In progress");
    expect(humanize("job-listed")).toBe("Job listed");
    expect(humanize("")).toBe("");
  });

  it("formats money", () => {
    expect(formatMoney(1500, "USD")).toContain("1,500");
    expect(formatMoney("nope")).toBe("—");
  });

  it("handles missing and invalid dates", () => {
    expect(formatDate(null)).toBe("—");
    expect(formatDate("not a date")).toBe("—");
    expect(formatDate("2026-01-15T00:00:00Z")).not.toBe("—");
  });
});
