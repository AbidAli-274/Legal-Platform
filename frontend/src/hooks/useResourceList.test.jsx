import { renderHook, waitFor } from "@testing-library/react";

import { useResourceList } from "./useResourceList";

it("exposes rows and count from a paginated response", async () => {
  const resource = { list: vi.fn().mockResolvedValue({ count: 3, results: [{ id: 1 }, { id: 2 }] }) };
  const { result } = renderHook(() => useResourceList(resource, { page: 1 }));
  await waitFor(() => expect(result.current.loading).toBe(false));
  expect(result.current.rows).toHaveLength(2);
  expect(result.current.count).toBe(3);
  expect(resource.list).toHaveBeenCalledWith({ page: 1 });
});

it("accepts a plain array response", async () => {
  const resource = { list: vi.fn().mockResolvedValue([{ id: 1 }]) };
  const { result } = renderHook(() => useResourceList(resource, {}));
  await waitFor(() => expect(result.current.loading).toBe(false));
  expect(result.current.count).toBe(1);
});
