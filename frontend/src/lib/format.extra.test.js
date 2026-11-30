import { formatDate, formatMoney, humanize } from "./format";

it("humanizes snake and kebab case", () => {
  expect(humanize("in_progress")).toBe("In progress");
  expect(humanize("job-listed")).toBe("Job listed");
  expect(humanize("")).toBe("");
});

it("formats money and falls back to a dash", () => {
  expect(formatMoney("1500", "USD")).toContain("1,500");
  expect(formatMoney("abc")).toBe("—");
});

it("returns a dash for missing or invalid dates", () => {
  expect(formatDate(null)).toBe("—");
  expect(formatDate("not a date")).toBe("—");
});
