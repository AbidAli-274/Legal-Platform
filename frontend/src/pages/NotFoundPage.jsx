import { Link } from "react-router-dom";

import EmptyState from "../components/EmptyState";

export default function NotFoundPage() {
  return (
    <EmptyState title="Page not found">
      That page does not exist. <Link to="/">Back to the dashboard</Link>.
    </EmptyState>
  );
}
