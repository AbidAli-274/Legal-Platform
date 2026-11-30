import { companies, contacts } from "../api/crm";
import FormField from "../components/FormField";
import FormModal from "../components/FormModal";
import ResourceSelect from "../components/ResourceSelect";
import { useForm } from "../hooks/useForm";
import { useMutation } from "../hooks/useMutation";

export default function ContactFormModal({ contact, onClose, onSaved }) {
  const form = useForm({
    first_name: contact?.first_name ?? "",
    last_name: contact?.last_name ?? "",
    email: contact?.email ?? "",
    phone: contact?.phone ?? "",
    job_title: contact?.job_title ?? "",
    company: contact?.company ? String(contact.company) : "",
  });
  const save = useMutation(
    (body) => (contact ? contacts.update(contact.id, body) : contacts.create(body)),
    { success: contact ? "Contact updated" : "Contact created" },
  );

  async function submit() {
    const body = { ...form.values, company: form.values.company || null };
    const saved = await save.run(body);
    if (saved) onSaved(saved);
  }

  return (
    <FormModal title={contact ? "Edit contact" : "New contact"} busy={save.busy} error={save.error} onSubmit={submit} onClose={onClose}>
      <FormField label="First name" required {...form.bind("first_name")} />
      <FormField label="Last name" {...form.bind("last_name")} />
      <FormField label="Email" type="email" {...form.bind("email")} />
      <FormField label="Phone" {...form.bind("phone")} />
      <FormField label="Job title" {...form.bind("job_title")} />
      <ResourceSelect label="Company" resource={companies} {...form.bind("company")} />
    </FormModal>
  );
}
