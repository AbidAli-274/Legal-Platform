import { screen } from "@testing-library/react";

import { renderWithProviders } from "../test/utils";
import DashboardPage from "./DashboardPage";

vi.mock("../api/firms", () => ({ firms: { list: vi.fn().mockResolvedValue({ count: 4, results: [] }) } }));
vi.mock("../api/jobs", () => ({
  jobDetails: { list: vi.fn().mockResolvedValue({ count: 120, results: [] }) },
  jobLinks: { list: vi.fn().mockResolvedValue({ count: 9, results: [] }) },
}));
vi.mock("../api/crm", () => ({
  pipeline: vi.fn().mockResolvedValue({ weighted_open_pipeline: "2500", won_total: "10000" }),
}));

it("shows totals from the API", async () => {
  renderWithProviders(<DashboardPage />);
  expect(await screen.findByText("120")).toBeInTheDocument();
  expect(screen.getByText("4")).toBeInTheDocument();
  expect(screen.getByText("Quick links")).toBeInTheDocument();
});
