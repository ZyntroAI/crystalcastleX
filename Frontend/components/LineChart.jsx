import "./LineChart.css";

export default function LineChart({ data = [] }) {
  const max = Math.max(...data);
  const points = data
    .map((v, i) => `${i * 40},${100 - (v / max) * 100}`)
    .join(" ");

  return (
    <svg width="300" height="120" className="chart">
      <polyline
        fill="none"
        stroke="#007bff"
        strokeWidth="2"
        points={points}
      />
    </svg>
  );
}
