---
name: add-react-page
description: Add a React page with API access, route, sidebar link and tests.
---

# Add a React page

1. API module: `export const things = createResource("/app/api/things")` in `frontend/src/api/`.
2. Page in `frontend/src/pages/ThingsPage.jsx`. For a list use `ResourceListPage` with `columns`, `filters` and `onRowClick`;
   for forms use `FormModal`, `FormField`, `useForm` and `useMutation` (toasts included).
3. Option lists that mirror backend choices go in `src/lib/choices.js`.
4. Route in `src/App.jsx` inside the protected `Layout` route; link in `src/layout/Sidebar.jsx`.
5. Test next to the page: `vi.mock("../api/...")`, `renderWithProviders`, assert rows, empty state and error state.
6. Run `npm test` when dependencies are installed.
