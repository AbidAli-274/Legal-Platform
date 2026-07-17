import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import FormModal from "./FormModal";

it("submits the form and shows errors", async () => {
  const onSubmit = vi.fn();
  render(
    <FormModal title="Edit" onSubmit={onSubmit} onClose={() => {}} error={new Error("Name is required")}>
      <input aria-label="name" />
    </FormModal>,
  );
  expect(screen.getByRole("alert")).toHaveTextContent("Name is required");
  await userEvent.click(screen.getByRole("button", { name: "Save" }));
  expect(onSubmit).toHaveBeenCalledTimes(1);
});

it("disables the buttons while busy", () => {
  render(<FormModal title="Edit" busy onSubmit={() => {}} onClose={() => {}} />);
  expect(screen.getByRole("button", { name: "Saving…" })).toBeDisabled();
  expect(screen.getByRole("button", { name: "Cancel" })).toBeDisabled();
});
