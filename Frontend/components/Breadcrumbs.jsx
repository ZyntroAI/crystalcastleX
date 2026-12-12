import "./Breadcrumbs.css";

export default function Breadcrumbs({ items = [] }) {
  return (
    <nav className="breadcrumbs">
      {items.map((item, index) => (
        <span key={item.label}>
          <a href={item.href}>{item.label}</a>
          {index < items.length - 1 && <span className="separator">/</span>}
        </span>
      ))}
    </nav>
  );
}
