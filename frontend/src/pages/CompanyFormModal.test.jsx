import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { companies } from "../api/crm";
import { renderWithProviders } from "../test/utils";
import CompanyFormModal from "./CompanyFormModal";

vi.mock("../api/crm", () => ({ companies: { create: vi.fn(), update: vi.fn() } }));

it("creates a company with the entered values", async () => {
  companies.create.mockResolvedValue({ id: 7, name: "Initech" });
  const onSaved = vi.fn();
  renderWithProviders(<CompanyFormModal onClose={() => {}} onSaved={onSaved} />);
  await userEvent.type(screen.getByLabelText("Name"), "Initech");
  await userEvent.click(screen.getByRole("button", { name: "Save" }));
  await waitFor(() => expect(onSaved).toHaveBeenCalledWith({ id: 7, name: "Initech" }));
  expect(companies.create).toHaveBeenCalledWith(expect.objectContaining({ name: "Initech" }));
});

it("updates an existing company", async () => {
  companies.update.mockResolvedValue({ id: 3, name: "Globex" });
  const onSaved = vi.fn();
  renderWithProviders(<CompanyFormModal company={{ id: 3, name: "Globex" }} onClose={() => {}} onSaved={onSaved} />);
  await userEvent.click(screen.getByRole("button", { name: "Save" }));
  await waitFor(() => expect(companies.update).toHaveBeenCalledWith(3, expect.any(Object)));
});
