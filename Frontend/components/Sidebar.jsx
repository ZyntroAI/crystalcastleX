import "./Sidebar.css";

export default function Sidebar({ items = [] }) {
  return (
    <aside className="sidebar">
      <ul>
        {items.map((item) => (
          <li key={item.label}>
            <a href={item.href}>{item.label}</a>
          </li>
        ))}
      </ul>
    </aside>
  );
}
