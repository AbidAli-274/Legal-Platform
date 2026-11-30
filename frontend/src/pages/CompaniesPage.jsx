import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { companies } from "../api/crm";
import ResourceListPage from "../components/ResourceListPage";
import { COMPANY_SIZES } from "../lib/choices";
import CompanyFormModal from "./CompanyFormModal";

const COLUMNS = [
  { key: "name", header: "Company" },
  { key: "industry", header: "Industry" },
  { key: "size", header: "Size" },
  { key: "contact_count", header: "Contacts" },
  { key: "deal_count", header: "Deals" },
];

export default function CompaniesPage() {
  const navigate = useNavigate();
  const [creating, setCreating] = useState(false);

  return (
    <>
      <ResourceListPage
        title="Companies"
        subtitle="Organisations you are talking to"
        resource={companies}
        columns={COLUMNS}
        filters={[{ name: "size", label: "Size", options: COMPANY_SIZES }]}
        onRowClick={(row) => navigate(`/crm/companies/${row.id}`)}
        actions={
          <button type="button" className="btn btn-primary" onClick={() => setCreating(true)}>
            New company
          </button>
        }
        emptyTitle="No companies yet"
      />
      {creating && (
        <CompanyFormModal
          onClose={() => setCreating(false)}
          onSaved={(saved) => navigate(`/crm/companies/${saved.id}`)}
        />
      )}
    </>
  );
}
