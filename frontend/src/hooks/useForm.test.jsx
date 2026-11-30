import { act, renderHook } from "@testing-library/react";

import { useForm } from "./useForm";

it("binds inputs and updates values", () => {
  const { result } = renderHook(() => useForm({ name: "" }));
  expect(result.current.bind("name").value).toBe("");
  act(() => result.current.bind("name").onChange({ target: { value: "Acme" } }));
  expect(result.current.values.name).toBe("Acme");
});

it("set updates a single field and keeps the others", () => {
  const { result } = renderHook(() => useForm({ a: "1", b: "2" }));
  act(() => result.current.set("a", "x"));
  expect(result.current.values).toEqual({ a: "x", b: "2" });
});
