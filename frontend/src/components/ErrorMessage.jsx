export default function ErrorMessage({ error, onRetry }) {
  if (!error) return null;
  return (
    <div className="error-message" role="alert">
      <span>{error.message || "Something went wrong."}</span>
      {onRetry && (
        <button type="button" className="btn" onClick={onRetry}>
          Retry
        </button>
      )}
    </div>
  );
}
