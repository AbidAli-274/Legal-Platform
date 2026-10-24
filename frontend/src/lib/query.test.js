import { buildQuery } from "./query";

describe("buildQuery", () => {
  it("skips empty values", () => {
    expect(buildQuery({ a: "1", b: "", c: null, d: undefined })).toBe("?a=1");
  });

  it("returns an empty string when there is nothing to send", () => {
    expect(buildQuery({})).toBe("");
    expect(buildQuery()).toBe("");
  });

  it("keeps false and zero", () => {
    expect(buildQuery({ open: false, page: 0 })).toBe("?open=false&page=0");
  });

  it("encodes special characters", () => {
    expect(buildQuery({ search: "a b&c" })).toBe("?search=a+b%26c");
  });
});
