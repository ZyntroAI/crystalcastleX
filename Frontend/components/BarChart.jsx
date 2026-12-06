import "./BarChart.css";

export default function BarChart({ data = [] }) {
  const max = Math.max(...data);

  return (
    <svg width="300" height="120" className="chart">
      {data.map((v, i) => (
        <rect
          key={i}
          x={i * 40}
          y={120 - (v / max) * 120}
          width="30"
          height={(v / max) * 120}
          fill="#28a745"
        />
      ))}
    </svg>
  );
}
