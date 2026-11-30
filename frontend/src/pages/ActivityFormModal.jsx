import { activities, companies, deals } from "../api/crm";
import FormField from "../components/FormField";
import FormModal from "../components/FormModal";
import ResourceSelect from "../components/ResourceSelect";
import { useForm } from "../hooks/useForm";
import { useMutation } from "../hooks/useMutation";
import { ACTIVITY_KINDS } from "../lib/choices";

/** Activities must be linked to a company or a deal; the API rejects them otherwise. */
export default function ActivityFormModal({ activity, onClose, onSaved }) {
  const form = useForm({
    kind: activity?.kind ?? "note",
    subject: activity?.subject ?? "",
    body: activity?.body ?? "",
    company: activity?.company ? String(activity.company) : "",
    deal: activity?.deal ? String(activity.deal) : "",
    due_at: activity?.due_at ? activity.due_at.slice(0, 16) : "",
  });
  const save = useMutation((body) => (activity ? activities.update(activity.id, body) : activities.create(body)), {
    success: activity ? "Activity updated" : "Activity created",
  });

  async function submit() {
    const { values } = form;
    const saved = await save.run({
      ...values,
      company: values.company || null,
      deal: values.deal || null,
      due_at: values.due_at ? new Date(values.due_at).toISOString() : null,
    });
    if (saved) onSaved(saved);
  }

  return (
    <FormModal title={activity ? "Edit activity" : "New activity"} busy={save.busy} error={save.error} onSubmit={submit} onClose={onClose}>
      <FormField label="Type" as="select" options={ACTIVITY_KINDS} {...form.bind("kind")} />
      <FormField label="Subject" required {...form.bind("subject")} />
      <FormField label="Details" as="textarea" {...form.bind("body")} />
      <ResourceSelect label="Company" resource={companies} {...form.bind("company")} />
      <ResourceSelect label="Deal" resource={deals} labelKey="title" {...form.bind("deal")} />
      <FormField label="Due" type="datetime-local" {...form.bind("due_at")} />
    </FormModal>
  );
}
