import { screen, waitFor } from "@testing-library/react";

import { jobDetails } from "../api/jobs";
import { renderWithProviders } from "../test/utils";
import JobSearchPage from "./JobSearchPage";

vi.mock("../api/jobs", () => ({
  jobDetails: { list: vi.fn(), get: vi.fn() },
}));

it("lists jobs returned by the API", async () => {
  jobDetails.list.mockResolvedValue({
    count: 1,
    results: [{ id: 1, job_title: "Associate", firm_name: "Acme LLP", city: "London", status: "Success" }],
  });
  renderWithProviders(<JobSearchPage />);
  expect(await screen.findByText("Associate")).toBeInTheDocument();
  expect(screen.getByText("Acme LLP")).toBeInTheDocument();
});

it("shows the empty state when nothing matches", async () => {
  jobDetails.list.mockResolvedValue({ count: 0, results: [] });
  renderWithProviders(<JobSearchPage />);
  expect(await screen.findByText("No jobs found")).toBeInTheDocument();
});

it("shows an error with a retry button", async () => {
  jobDetails.list.mockRejectedValue(new Error("Server exploded"));
  renderWithProviders(<JobSearchPage />);
  await waitFor(() => expect(screen.getByRole("alert")).toHaveTextContent("Server exploded"));
  expect(screen.getByRole("button", { name: "Retry" })).toBeInTheDocument();
});
