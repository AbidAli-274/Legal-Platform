import FormField from "./FormField";
import { useFetch } from "../hooks/useFetch";

/** A select populated from a list endpoint. ``labelKey`` picks the display field. */
export default function ResourceSelect({ resource, labelKey = "name", label, blank = "None", ...props }) {
  const { data } = useFetch(() => resource.list({ page_size: 100 }), [resource]);
  const rows = data?.results ?? [];
  const options = [{ value: "", label: blank }, ...rows.map((row) => ({ value: String(row.id), label: row[labelKey] }))];
  return <FormField label={label} as="select" options={options} {...props} />;
}
