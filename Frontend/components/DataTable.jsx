import { useState } from "react";
import "./DataTable.css";

export default function DataTable({ columns = [], data = [] }) {
  const [sortCol, setSortCol] = useState(null);
  const [sortDir, setSortDir] = useState("asc");
  const [filter, setFilter] = useState("");

  function sort(col) {
    const dir = sortCol === col && sortDir === "asc" ? "desc" : "asc";
    setSortCol(col);
    setSortDir(dir);
  }

  const filtered = data.filter((row) =>
    JSON.stringify(row).toLowerCase().includes(filter.toLowerCase())
  );

  const sorted = [...filtered].sort((a, b) => {
    if (!sortCol) return 0;
    const valA = a[sortCol];
    const valB = b[sortCol];
    return sortDir === "asc"
      ? valA > valB ? 1 : -1
      : valA < valB ? 1 : -1;
  });

  return (
    <div className="datatable">
      <input
        className="datatable-filter"
        placeholder="Filter..."
        value={filter}
        onChange={(e) => setFilter(e.target.value)}
      />

      <table>
        <thead>
          <tr>
            {columns.map((col) => (
              <th key={col} onClick={() => sort(col)}>
                {col} {sortCol === col ? (sortDir === "asc" ? "▲" : "▼") : ""}
              </th>
            ))}
          </tr>
        </thead>

        <tbody>
          {sorted.map((row, i) => (
            <tr key={i}>
              {columns.map((col) => (
                <td key={col}>{row[col]}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
