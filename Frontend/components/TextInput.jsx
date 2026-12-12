import "./TextInput.css";

export default function TextInput({ label, value, onChange, type = "text", error }) {
  return (
    <div className="input-group">
      {label && <label>{label}</label>}
      <input
        type={type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className={error ? "error" : ""}
      />
      {error && <span className="error-msg">{error}</span>}
    </div>
  );
}
