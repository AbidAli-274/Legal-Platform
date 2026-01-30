import { buildQuery } from "../lib/query";
import { getToken, setToken } from "../lib/storage";

export class ApiError extends Error {
  constructor(status, data) {
    super(extractMessage(status, data));
    this.name = "ApiError";
    this.status = status;
    this.data = data;
  }
}

function extractMessage(status, data) {
  if (data && typeof data === "object") {
    if (typeof data.detail === "string") return data.detail;
    const first = Object.entries(data)[0];
    if (first) {
      const [field, messages] = first;
      const text = Array.isArray(messages) ? messages.join(" ") : String(messages);
      return field === "non_field_errors" ? text : `${field}: ${text}`;
    }
  }
  return `Request failed (${status})`;
}

/** Called when the API says the session is no longer valid. */
let onUnauthorized = () => {};
export function setUnauthorizedHandler(handler) {
  onUnauthorized = handler;
}

export async function request(path, { method = "GET", body, params } = {}) {
  const headers = { Accept: "application/json" };
  const token = getToken();
  if (token) headers.Authorization = `Token ${token}`;
  if (body !== undefined) headers["Content-Type"] = "application/json";

  const response = await fetch(`${path}${buildQuery(params)}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  if (response.status === 204) return null;
  const text = await response.text();
  const data = text ? safeParse(text) : null;

  if (!response.ok) {
    if (response.status === 401 && token) {
      setToken(null);
      onUnauthorized();
    }
    throw new ApiError(response.status, data);
  }
  return data;
}

function safeParse(text) {
  try {
    return JSON.parse(text);
  } catch {
    return { detail: text.slice(0, 200) };
  }
}
