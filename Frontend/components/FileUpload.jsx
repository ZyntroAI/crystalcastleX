import "./FileUpload.css";

export default function FileUpload({ label, onChange }) {
  return (
    <div className="file-group">
      {label && <label>{label}</label>}
      <input type="file" onChange={(e) => onChange(e.target.files[0])} />
    </div>
  );
}
