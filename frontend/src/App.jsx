import { Route, Routes } from "react-router-dom";

import ProtectedRoute from "./components/ProtectedRoute";
import Layout from "./layout/Layout";
import ActivitiesPage from "./pages/ActivitiesPage";
import CareerLinksPage from "./pages/CareerLinksPage";
import CompaniesPage from "./pages/CompaniesPage";
import CompanyDetailPage from "./pages/CompanyDetailPage";
import ContactsPage from "./pages/ContactsPage";
import DashboardPage from "./pages/DashboardPage";
import DealDetailPage from "./pages/DealDetailPage";
import DealsPage from "./pages/DealsPage";
import FirmDetailPage from "./pages/FirmDetailPage";
import FirmsPage from "./pages/FirmsPage";
import JobLinksPage from "./pages/JobLinksPage";
import JobSearchPage from "./pages/JobSearchPage";
import ListingPagesPage from "./pages/ListingPagesPage";
import LoginPage from "./pages/LoginPage";
import NotFoundPage from "./pages/NotFoundPage";
import ServicesPage from "./pages/ServicesPage";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<Layout />}>
          <Route index element={<DashboardPage />} />
          <Route path="jobs" element={<JobSearchPage />} />
          <Route path="firms" element={<FirmsPage />} />
          <Route path="firms/:id" element={<FirmDetailPage />} />
          <Route path="job-links" element={<JobLinksPage />} />
          <Route path="listing-pages" element={<ListingPagesPage />} />
          <Route path="career-links" element={<CareerLinksPage />} />
          <Route path="crm/deals" element={<DealsPage />} />
          <Route path="crm/deals/:id" element={<DealDetailPage />} />
          <Route path="crm/companies" element={<CompaniesPage />} />
          <Route path="crm/companies/:id" element={<CompanyDetailPage />} />
          <Route path="crm/contacts" element={<ContactsPage />} />
          <Route path="crm/activities" element={<ActivitiesPage />} />
          <Route path="services" element={<ServicesPage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Route>
    </Routes>
  );
}
