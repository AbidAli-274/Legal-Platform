import { useAuth } from "../context/AuthContext";

export default function Topbar() {
  const { user, logout } = useAuth();
  return (
    <div className="topbar row">
      <span className="spacer" />
      <span className="muted">{user?.email}</span>
      <button type="button" className="btn" onClick={logout}>
        Sign out
      </button>
    </div>
  );
}
