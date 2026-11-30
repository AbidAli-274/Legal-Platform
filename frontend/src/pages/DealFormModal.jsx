import { companies, contacts, deals } from "../api/crm";
import FormField from "../components/FormField";
import FormModal from "../components/FormModal";
import ResourceSelect from "../components/ResourceSelect";
import { useForm } from "../hooks/useForm";
import { useMutation } from "../hooks/useMutation";

/** Create or edit a deal. The stage is changed with the move action, not here. */
export default function DealFormModal({ deal, onClose, onSaved }) {
  const form = useForm({
    title: deal?.title ?? "",
    company: deal?.company ? String(deal.company) : "",
    contact: deal?.contact ? String(deal.contact) : "",
    amount: deal?.amount ?? "",
    currency: deal?.currency ?? "USD",
    expected_close_date: deal?.expected_close_date ?? "",
  });
  const save = useMutation((body) => (deal ? deals.update(deal.id, body) : deals.create(body)), {
    success: deal ? "Deal updated" : "Deal created",
  });

  async function submit() {
    const { values } = form;
    const saved = await save.run({
      ...values,
      contact: values.contact || null,
      expected_close_date: values.expected_close_date || null,
      amount: values.amount === "" ? 0 : values.amount,
    });
    if (saved) onSaved(saved);
  }

  return (
    <FormModal title={deal ? "Edit deal" : "New deal"} busy={save.busy} error={save.error} onSubmit={submit} onClose={onClose}>
      <FormField label="Title" required {...form.bind("title")} />
      <ResourceSelect label="Company" blank="Select a company" required resource={companies} {...form.bind("company")} />
      <ResourceSelect label="Contact" resource={contacts} labelKey="full_name" {...form.bind("contact")} />
      <FormField label="Amount" type="number" min="0" step="0.01" {...form.bind("amount")} />
      <FormField label="Currency" maxLength={3} {...form.bind("currency")} />
      <FormField label="Expected close date" type="date" {...form.bind("expected_close_date")} />
    </FormModal>
  );
}
