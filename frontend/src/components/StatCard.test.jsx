import { render, screen } from "@testing-library/react";

import StatCard from "./StatCard";

it("shows the label, value and hint", () => {
  render(<StatCard label="Firms" value={12} hint="3 new" />);
  expect(screen.getByText("Firms")).toBeInTheDocument();
  expect(screen.getByText("12")).toBeInTheDocument();
  expect(screen.getByText("3 new")).toBeInTheDocument();
});

it("falls back to a dash without a value", () => {
  render(<StatCard label="Firms" />);
  expect(screen.getByText("—")).toBeInTheDocument();
});
