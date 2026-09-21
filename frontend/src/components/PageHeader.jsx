export default function PageHeader({ title, subtitle, actions }) {
  return (
    <header className="page-header row">
      <div>
        <h1>{title}</h1>
        {subtitle && <p className="muted">{subtitle}</p>}
      </div>
      <span className="spacer" />
      {actions}
    </header>
  );
}
