import "./PieChart.css";

export default function PieChart({ data = [] }) {
  const total = data.reduce((a, b) => a + b, 0);
  let cumulative = 0;

  return (
    <svg width="150" height="150" viewBox="0 0 32 32" className="chart">
      {data.map((v, i) => {
        const start = (cumulative / total) * 100;
        cumulative += v;
        const end = (cumulative / total) * 100;

        return (
          <circle
            key={i}
            r="16"
            cx="16"
            cy="16"
            fill="transparent"
            stroke={["#007bff", "#28a745", "#ffc107", "#dc3545"][i % 4]}
            strokeWidth="32"
            strokeDasharray={`${end - start} ${100 - (end - start)}`}
            strokeDashoffset={-start}
          />
        );
      })}
    </svg>
  );
}
