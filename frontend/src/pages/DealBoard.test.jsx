import { fireEvent, render, screen, within } from "@testing-library/react";

import DealBoard from "./DealBoard";

const DEALS = [
  { id: 1, title: "Licence", company_name: "Globex", stage: "lead", amount: "1000", currency: "USD" },
  { id: 2, title: "Renewal", company_name: "Initech", stage: "won", amount: "500", currency: "USD" },
];

it("puts each deal in its stage column", () => {
  render(<DealBoard deals={DEALS} onOpen={() => {}} onMove={() => {}} />);
  expect(within(screen.getByLabelText("Lead")).getByText("Licence")).toBeInTheDocument();
  expect(within(screen.getByLabelText("Won")).getByText("Renewal")).toBeInTheDocument();
});

it("opens a deal when its card is clicked", () => {
  const onOpen = vi.fn();
  render(<DealBoard deals={DEALS} onOpen={onOpen} onMove={() => {}} />);
  fireEvent.click(screen.getByText("Licence"));
  expect(onOpen).toHaveBeenCalledWith(DEALS[0]);
});

it("moves a deal when it is dropped on another column", () => {
  const onMove = vi.fn();
  render(<DealBoard deals={DEALS} onOpen={() => {}} onMove={onMove} />);
  const dataTransfer = { getData: () => "1", setData: () => {} };
  fireEvent.drop(screen.getByLabelText("Qualified"), { dataTransfer });
  expect(onMove).toHaveBeenCalledWith(DEALS[0], "qualified");
});

it("ignores a drop on the deal's own column", () => {
  const onMove = vi.fn();
  render(<DealBoard deals={DEALS} onOpen={() => {}} onMove={onMove} />);
  fireEvent.drop(screen.getByLabelText("Lead"), { dataTransfer: { getData: () => "1" } });
  expect(onMove).not.toHaveBeenCalled();
});
