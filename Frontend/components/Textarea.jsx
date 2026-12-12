import "./Textarea.css";

export default function Textarea({ label, value, onChange }) {
  return (
    <div className="textarea-group">
      {label && <label>{label}</label>}
      <textarea value={value} onChange={(e) => onChange(e.target.value)} />
    </div>
  );
}
