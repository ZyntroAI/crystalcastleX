import "./DatePicker.css";

export default function DatePicker({ label, value, onChange }) {
  return (
    <div className="date-group">
      {label && <label>{label}</label>}
      <input type="date" value={value} onChange={(e) => onChange(e.target.value)} />
    </div>
  );
}
