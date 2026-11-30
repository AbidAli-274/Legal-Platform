import { request } from "./client";

export const health = () => request("/health/");
export const weeklyStatus = () => request("/weekly/status/");
export const triggerWeekly = () => request("/weekly/trigger/", { method: "POST" });
export const cleanupStatus = () => request("/cleanup/status/");
export const triggerCleanup = () => request("/cleanup/trigger/", { method: "POST" });
