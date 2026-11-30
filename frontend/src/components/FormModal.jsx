import Modal from "./Modal";

/** A modal wrapping a form with Cancel/Save buttons. ``onSubmit`` receives the event. */
export default function FormModal({ title, busy, error, onSubmit, onClose, submitLabel = "Save", children }) {
  const formId = "form-modal";
  return (
    <Modal
      title={title}
      onClose={onClose}
      footer={
        <>
          <button type="button" className="btn" onClick={onClose} disabled={busy}>
            Cancel
          </button>
          <button type="submit" form={formId} className="btn btn-primary" disabled={busy}>
            {busy ? "Saving…" : submitLabel}
          </button>
        </>
      }
    >
      <form
        id={formId}
        onSubmit={(event) => {
          event.preventDefault();
          onSubmit(event);
        }}
      >
        {error && (
          <div className="error-message" role="alert">
            {error.message}
          </div>
        )}
        {children}
      </form>
    </Modal>
  );
}
