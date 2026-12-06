import "./Navbar.css";

export default function Navbar({ brand, links = [] }) {
  return (
    <nav className="navbar">
      <div className="navbar-brand">{brand}</div>
      <ul className="navbar-links">
        {links.map((link) => (
          <li key={link.label}>
            <a href={link.href}>{link.label}</a>
          </li>
        ))}
      </ul>
    </nav>
  );
}
