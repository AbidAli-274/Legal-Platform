import { createResource } from "./resource";

export const companies = createResource("/crm/api/companies");
export const contacts = createResource("/crm/api/contacts");
export const deals = createResource("/crm/api/deals");
export const activities = createResource("/crm/api/activities");
export const tags = createResource("/crm/api/tags");

export const moveDeal = (id, stage, note = "") => deals.action(id, "move", { body: { stage, note } });
export const completeActivity = (id) => activities.action(id, "complete");
export const pipeline = () => deals.collection("pipeline");
