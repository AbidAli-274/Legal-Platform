import { companies } from "../api/crm";
import FormField from "../components/FormField";
import FormModal from "../components/FormModal";
import { useForm } from "../hooks/useForm";
import { useMutation } from "../hooks/useMutation";
import { COMPANY_SIZES } from "../lib/choices";

const SIZE_OPTIONS = [{ value: "", label: "Not set" }, ...COMPANY_SIZES];

/** Create a company, or edit one when ``company`` is given. */
export default function CompanyFormModal({ company, onClose, onSaved }) {
  const form = useForm({
    name: company?.name ?? "",
    website: company?.website ?? "",
    industry: company?.industry ?? "",
    size: company?.size ?? "",
    notes: company?.notes ?? "",
  });
  const save = useMutation(
    (body) => (company ? companies.update(company.id, body) : companies.create(body)),
    { success: company ? "Company updated" : "Company created" },
  );

  async function submit() {
    const saved = await save.run(form.values);
    if (saved) onSaved(saved);
  }

  return (
    <FormModal
      title={company ? "Edit company" : "New company"}
      busy={save.busy}
      error={save.error}
      onSubmit={submit}
      onClose={onClose}
    >
      <FormField label="Name" required {...form.bind("name")} />
      <FormField label="Website" type="url" placeholder="https://" {...form.bind("website")} />
      <FormField label="Industry" {...form.bind("industry")} />
      <FormField label="Size" as="select" options={SIZE_OPTIONS} {...form.bind("size")} />
      <FormField label="Notes" as="textarea" {...form.bind("notes")} />
    </FormModal>
  );
}
