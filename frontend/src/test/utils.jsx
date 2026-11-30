import { render } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import { ToastProvider } from "../context/ToastContext";

/** Render a component inside a router and toast provider. */
export function renderWithProviders(ui, { route = "/" } = {}) {
  return render(
    <MemoryRouter initialEntries={[route]}>
      <ToastProvider>{ui}</ToastProvider>
    </MemoryRouter>,
  );
}
