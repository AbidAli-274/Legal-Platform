import { NavLink } from "react-router-dom";

const SECTIONS = [
  {
    title: "Overview",
    links: [{ to: "/", label: "Dashboard", end: true }],
  },
  {
    title: "Jobs",
    links: [
      { to: "/jobs", label: "Job search" },
      { to: "/firms", label: "Firms" },
      { to: "/job-links", label: "Job links" },
      { to: "/listing-pages", label: "Listing pages" },
      { to: "/career-links", label: "Career links" },
    ],
  },
  {
    title: "CRM",
    links: [
      { to: "/crm/deals", label: "Deals" },
      { to: "/crm/companies", label: "Companies" },
      { to: "/crm/contacts", label: "Contacts" },
      { to: "/crm/activities", label: "Activities" },
    ],
  },
  {
    title: "Operations",
    links: [{ to: "/services", label: "Services" }],
  },
];

export default function Sidebar() {
  return (
    <nav className="sidebar" aria-label="Main">
      <div className="brand">Legal Data</div>
      {SECTIONS.map((section) => (
        <div key={section.title} className="nav-section">
          <div className="nav-title">{section.title}</div>
          {section.links.map((link) => (
            <NavLink key={link.to} to={link.to} end={link.end} className="nav-link">
              {link.label}
            </NavLink>
          ))}
        </div>
      ))}
    </nav>
  );
}
