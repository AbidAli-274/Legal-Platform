import { render, screen } from "@testing-library/react";

import DetailList from "./DetailList";

it("renders labels and values, using a dash for empty ones", () => {
  render(<DetailList items={[["City", "London"], ["Notes", ""], ["Count", 0]]} />);
  expect(screen.getByText("London")).toBeInTheDocument();
  expect(screen.getByText("City")).toBeInTheDocument();
  expect(screen.getByText("—")).toBeInTheDocument();
  expect(screen.getByText("0")).toBeInTheDocument();
});
