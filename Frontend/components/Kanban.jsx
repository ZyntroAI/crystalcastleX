import "./Kanban.css";

export default function Kanban({ columns = [] }) {
  return (
    <div className="kanban">
      {columns.map((col, i) => (
        <div key={i} className="kanban-column">
          <h3>{col.title}</h3>
          {col.items.map((item, j) => (
            <div key={j} className="kanban-card">{item}</div>
          ))}
        </div>
      ))}
    </div>
  );
}
