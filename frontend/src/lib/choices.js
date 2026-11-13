/** Option lists that mirror the backend's model choices. */
const make = (values) => values.map((value) => ({ value, label: value.charAt(0).toUpperCase() + value.slice(1).replace(/[-_]/g, " ") }));

export const PROCESSING_STATUSES = make(["pending", "in_progress", "completed", "failed", "skipped"]);
export const FIRM_STATUSES = make(["pending", "processing", "completed", "failed"]);
export const LISTING_PAGE_STATUSES = make(["job-listed", "visited", "error"]);
export const COOKIE_STATUSES = make(["success", "failed"]);
export const MANUAL_CHECK_STATUSES = make(["pending", "flagged", "cleared"]);
export const COMPANY_SIZES = [
  { value: "small", label: "1-50" },
  { value: "medium", label: "51-500" },
  { value: "large", label: "501+" },
];
export const DEAL_STAGES = make(["lead", "qualified", "proposal", "negotiation", "won", "lost"]);
export const ACTIVITY_KINDS = make(["call", "email", "meeting", "note", "task"]);
