import { ApiError, request, setUnauthorizedHandler } from "./client";
import { getToken, setToken } from "../lib/storage";

function mockFetch(status, body) {
  global.fetch = vi.fn().mockResolvedValue({
    ok: status >= 200 && status < 300,
    status,
    text: () => Promise.resolve(body === undefined ? "" : JSON.stringify(body)),
  });
}

afterEach(() => {
  setToken(null);
  vi.restoreAllMocks();
});

describe("request", () => {
  it("sends the token and query parameters", async () => {
    setToken("abc");
    mockFetch(200, { ok: true });
    await request("/x/", { params: { page: 2, empty: "" } });
    const [url, options] = fetch.mock.calls[0];
    expect(url).toBe("/x/?page=2");
    expect(options.headers.Authorization).toBe("Token abc");
  });

  it("returns null for 204 responses", async () => {
    mockFetch(204);
    expect(await request("/x/", { method: "DELETE" })).toBeNull();
  });

  it("raises ApiError with a readable message", async () => {
    mockFetch(400, { email: ["Enter a valid email."] });
    await expect(request("/x/")).rejects.toMatchObject({
      name: "ApiError",
      status: 400,
      message: "email: Enter a valid email.",
    });
  });

  it("clears the token and notifies on 401", async () => {
    setToken("abc");
    const handler = vi.fn();
    setUnauthorizedHandler(handler);
    mockFetch(401, { detail: "Invalid token." });
    await expect(request("/x/")).rejects.toBeInstanceOf(ApiError);
    expect(getToken()).toBeNull();
    expect(handler).toHaveBeenCalled();
  });
});
