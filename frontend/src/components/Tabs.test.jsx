import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import Tabs from "./Tabs";

const TABS = [{ id: "a", label: "Alpha" }, { id: "b", label: "Beta" }];

it("marks the active tab and reports clicks", async () => {
  const onChange = vi.fn();
  render(<Tabs tabs={TABS} active="a" onChange={onChange} />);
  expect(screen.getByRole("tab", { name: "Alpha" })).toHaveAttribute("aria-selected", "true");
  await userEvent.click(screen.getByRole("tab", { name: "Beta" }));
  expect(onChange).toHaveBeenCalledWith("b");
});
