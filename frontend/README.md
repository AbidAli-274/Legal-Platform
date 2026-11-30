# Frontend

React 18 single-page app built with Vite. It talks to the Django API through a dev proxy
(`vite.config.js`) or, in Docker, through nginx.

## Run it

```bash
cp .env.example .env.local   # optional: change VITE_BACKEND_URL
npm install
npm run dev                  # http://localhost:5173
npm test                     # Vitest + Testing Library
npm run build                # production bundle in dist/
```

Sign in with a staff account (`python manage.py createsuperuser` in the backend).

## Structure

| Path | Purpose |
| --- | --- |
| `src/api/` | `request` client, `createResource` CRUD helper and one module per backend app |
| `src/context/` | Auth (token + user) and toast notifications |
| `src/hooks/` | `useFetch`, `useResourceList`, `useMutation`, `useForm`, `useListState` |
| `src/components/` | Shared UI: tables, forms, modals, filters, badges |
| `src/layout/` | App shell, sidebar and top bar |
| `src/pages/` | One file per screen |

## Screens

Dashboard, job search, firms (with detail), job links, listing pages, career links,
CRM (deals board and detail, companies, contacts, activities) and services.
All screens except sign-in require a staff token; a 401 response signs the user out.
