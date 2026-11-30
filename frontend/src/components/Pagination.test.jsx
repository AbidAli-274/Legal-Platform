import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import Pagination from "./Pagination";

it("renders nothing for a single page", () => {
  const { container } = render(<Pagination page={1} count={5} onChange={() => {}} />);
  expect(container).toBeEmptyDOMElement();
});

it("pages forwards and backwards within bounds", async () => {
  const onChange = vi.fn();
  render(<Pagination page={2} count={50} onChange={onChange} />);
  await userEvent.click(screen.getByRole("button", { name: "Next" }));
  await userEvent.click(screen.getByRole("button", { name: "Previous" }));
  expect(onChange).toHaveBeenNthCalledWith(1, 3);
  expect(onChange).toHaveBeenNthCalledWith(2, 1);
});

it("disables Previous on the first page", () => {
  render(<Pagination page={1} count={50} onChange={() => {}} />);
  expect(screen.getByRole("button", { name: "Previous" })).toBeDisabled();
});
