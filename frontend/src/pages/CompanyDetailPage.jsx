import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { companies } from "../api/crm";
import ConfirmDialog from "../components/ConfirmDialog";
import DataTable from "../components/DataTable";
import DetailList from "../components/DetailList";
import ErrorMessage from "../components/ErrorMessage";
import PageHeader from "../components/PageHeader";
import Spinner from "../components/Spinner";
import StatusBadge from "../components/StatusBadge";
import Tabs from "../components/Tabs";
import { useFetch } from "../hooks/useFetch";
import { useMutation } from "../hooks/useMutation";
import { formatDate, formatMoney } from "../lib/format";
import CompanyFormModal from "./CompanyFormModal";

const TABS = [
  { id: "overview", label: "Overview" },
  { id: "contacts", label: "Contacts" },
  { id: "deals", label: "Deals" },
];

const CONTACT_COLUMNS = [
  { key: "full_name", header: "Name" },
  { key: "email", header: "Email" },
  { key: "job_title", header: "Title" },
];

const DEAL_COLUMNS = [
  { key: "title", header: "Deal" },
  { key: "stage", header: "Stage", render: (row) => <StatusBadge status={row.stage} /> },
  { key: "amount", header: "Amount", render: (row) => formatMoney(row.amount, row.currency) },
];

export default function CompanyDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [tab, setTab] = useState("overview");
  const [editing, setEditing] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const company = useFetch(() => companies.get(id), [id]);
  const related = useFetch(
    () => (tab === "overview" ? Promise.resolve(null) : companies.collection(`${id}/${tab}`)),
    [id, tab],
  );
  const remove = useMutation(() => companies.remove(id), { success: "Company deleted" });

  if (company.loading && !company.data) return <Spinner />;
  if (company.error) return <ErrorMessage error={company.error} onRetry={company.reload} />;
  const data = company.data;

  async function confirmDelete() {
    await remove.run();
    navigate("/crm/companies");
  }

  return (
    <>
      <PageHeader
        title={data.name}
        subtitle={data.industry}
        actions={
          <>
            <Link className="btn" to="/crm/companies">Back</Link>
            <button type="button" className="btn" onClick={() => setEditing(true)}>Edit</button>
            <button type="button" className="btn btn-danger" onClick={() => setConfirming(true)}>Delete</button>
          </>
        }
      />
      <Tabs tabs={TABS} active={tab} onChange={setTab} />
      {tab === "overview" && (
        <div className="card">
          <DetailList
            items={[
              ["Website", data.website],
              ["Industry", data.industry],
              ["Size", data.size],
              ["Linked firm", data.firm_domain],
              ["Created", formatDate(data.created_at)],
              ["Notes", data.notes],
            ]}
          />
        </div>
      )}
      {tab !== "overview" && (
        <>
          <ErrorMessage error={related.error} onRetry={related.reload} />
          {related.loading ? (
            <Spinner />
          ) : (
            <DataTable
              columns={tab === "contacts" ? CONTACT_COLUMNS : DEAL_COLUMNS}
              rows={related.data}
              onRowClick={(row) => tab === "contacts" ? navigate(`/crm/contacts?search=${encodeURIComponent(row.full_name)}`) : navigate(`/crm/deals/${row.id}`)}
              emptyTitle={`No ${tab} yet`}
            />
          )}
        </>
      )}
      {editing && (
        <CompanyFormModal
          company={data}
          onClose={() => setEditing(false)}
          onSaved={() => {
            setEditing(false);
            company.reload();
          }}
        />
      )}
      {confirming && (
        <ConfirmDialog
          title="Delete company"
          message={`Delete ${data.name}? Its deals and activities are deleted too.`}
          busy={remove.busy}
          onConfirm={confirmDelete}
          onCancel={() => setConfirming(false)}
        />
      )}
    </>
  );
}
