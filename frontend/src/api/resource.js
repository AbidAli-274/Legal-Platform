import { request } from "./client";

/** CRUD helpers for a DRF ModelViewSet mounted at ``base`` (no trailing slash). */
export function createResource(base) {
  return {
    list: (params) => request(`${base}/`, { params }),
    get: (id) => request(`${base}/${id}/`),
    create: (body) => request(`${base}/`, { method: "POST", body }),
    update: (id, body) => request(`${base}/${id}/`, { method: "PATCH", body }),
    remove: (id) => request(`${base}/${id}/`, { method: "DELETE" }),
    action: (id, name, { method = "POST", body, params } = {}) =>
      request(`${base}/${id}/${name}/`, { method, body, params }),
    collection: (name, params) => request(`${base}/${name}/`, { params }),
  };
}
