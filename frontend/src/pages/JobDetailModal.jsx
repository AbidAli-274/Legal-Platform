import { jobDetails } from "../api/jobs";
import DetailList from "../components/DetailList";
import ErrorMessage from "../components/ErrorMessage";
import Modal from "../components/Modal";
import Spinner from "../components/Spinner";
import StatusBadge from "../components/StatusBadge";
import { useFetch } from "../hooks/useFetch";
import { formatDateTime } from "../lib/format";

export default function JobDetailModal({ id, onClose }) {
  const { data, loading, error } = useFetch(() => jobDetails.get(id), [id]);
  return (
    <Modal title={data?.job_title || "Job detail"} onClose={onClose}>
      <ErrorMessage error={error} />
      {loading && <Spinner />}
      {data && (
        <>
          <DetailList
            items={[
              ["Firm", data.firm_name],
              ["Practice area", data.practice_area],
              ["Seniority", data.seniority_level],
              ["City", data.city],
              ["Status", <StatusBadge key="s" status={data.status} />],
              ["Found", formatDateTime(data.created_at)],
            ]}
          />
          {data.job_description && (
            <>
              <h3>Description</h3>
              <p className="pre-wrap">{data.job_description}</p>
            </>
          )}
          {data.job_url && (
            <p>
              <a href={data.job_url} target="_blank" rel="noreferrer">
                Open original posting
              </a>
            </p>
          )}
        </>
      )}
    </Modal>
  );
}
