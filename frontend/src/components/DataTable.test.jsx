import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import DataTable from "./DataTable";

const COLUMNS = [{ key: "name", header: "Name" }, { key: "city", header: "City" }];

it("renders rows and uses a dash for missing values", () => {
  render(<DataTable columns={COLUMNS} rows={[{ id: 1, name: "Acme", city: null }]} />);
  expect(screen.getByText("Acme")).toBeInTheDocument();
  expect(screen.getByText("—")).toBeInTheDocument();
});

it("shows the empty state without rows", () => {
  render(<DataTable columns={COLUMNS} rows={[]} emptyTitle="Nothing" />);
  expect(screen.getByText("Nothing")).toBeInTheDocument();
});

it("calls onRowClick with the row", async () => {
  const onRowClick = vi.fn();
  const row = { id: 1, name: "Acme", city: "Rome" };
  render(<DataTable columns={COLUMNS} rows={[row]} onRowClick={onRowClick} />);
  await userEvent.click(screen.getByText("Acme"));
  expect(onRowClick).toHaveBeenCalledWith(row);
});
