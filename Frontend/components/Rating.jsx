import "./Rating.css";

export default function Rating({ value, max = 5, onChange }) {
  return (
    <div className="rating">
      {Array.from({ length: max }, (_, i) => (
        <span
          key={i}
          className={`star ${i < value ? "filled" : ""}`}
          onClick={() => onChange(i + 1)}
        >
          ★
        </span>
      ))}
    </div>
  );
}
