---
description: Add a React page with route, sidebar link and test
argument-hint: <PageName> <resource>
allowed-tools: Read, Grep, Glob, Edit, Write
---

Create a page for: $ARGUMENTS

Follow the add-react-page skill: build on `ResourceListPage` when it is a plain list, add the `src/api` resource if missing,
register the route in `App.jsx`, add a sidebar link, and write a Vitest test with `renderWithProviders`.
