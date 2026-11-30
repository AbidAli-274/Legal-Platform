import { useState } from "react";

import { contacts } from "../api/crm";
import ConfirmDialog from "../components/ConfirmDialog";
import ResourceListPage from "../components/ResourceListPage";
import { useMutation } from "../hooks/useMutation";
import ContactFormModal from "./ContactFormModal";

export default function ContactsPage() {
  const [editing, setEditing] = useState(null); // contact, "new" or null
  const [deleting, setDeleting] = useState(null);
  const [version, setVersion] = useState(0);
  const remove = useMutation((id) => contacts.remove(id), { success: "Contact deleted" });

  const columns = [
    { key: "full_name", header: "Name" },
    { key: "company_name", header: "Company" },
    { key: "email", header: "Email" },
    { key: "job_title", header: "Title" },
    {
      key: "actions",
      header: "",
      render: (row) => (
        <button
          type="button"
          className="btn btn-danger"
          onClick={(event) => {
            event.stopPropagation();
            setDeleting(row);
          }}
        >
          Delete
        </button>
      ),
    },
  ];

  async function confirmDelete() {
    await remove.run(deleting.id);
    setDeleting(null);
    setVersion((v) => v + 1);
  }

  return (
    <>
      <ResourceListPage
        key={version}
        title="Contacts"
        subtitle="People at the companies you work with"
        resource={contacts}
        columns={columns}
        onRowClick={async (row) => setEditing(await contacts.get(row.id))}
        actions={
          <button type="button" className="btn btn-primary" onClick={() => setEditing("new")}>
            New contact
          </button>
        }
        emptyTitle="No contacts yet"
      />
      {editing && (
        <ContactFormModal
          contact={editing === "new" ? null : editing}
          onClose={() => setEditing(null)}
          onSaved={() => {
            setEditing(null);
            setVersion((v) => v + 1);
          }}
        />
      )}
      {deleting && (
        <ConfirmDialog
          title="Delete contact"
          message={`Delete ${deleting.full_name}?`}
          busy={remove.busy}
          onConfirm={confirmDelete}
          onCancel={() => setDeleting(null)}
        />
      )}
    </>
  );
}
