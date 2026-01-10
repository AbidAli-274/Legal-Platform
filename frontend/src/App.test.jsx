import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import App from "./App";
import { AuthProvider } from "./context/AuthContext";
import { ToastProvider } from "./context/ToastContext";

function renderAt(route) {
  return render(
    <MemoryRouter initialEntries={[route]}>
      <ToastProvider>
        <AuthProvider>
          <App />
        </AuthProvider>
      </ToastProvider>
    </MemoryRouter>,
  );
}

beforeEach(() => window.localStorage.clear());

it("redirects anonymous visitors to the sign-in page", () => {
  renderAt("/crm/deals");
  expect(screen.getByRole("heading", { name: "Sign in" })).toBeInTheDocument();
});

it("shows the sign-in page directly", () => {
  renderAt("/login");
  expect(screen.getByRole("heading", { name: "Sign in" })).toBeInTheDocument();
});
