import "./Tooltip.css";

export default function Tooltip({ text, children }) {
  return (
    <span className="tooltip-wrapper">
      {children}
      <span className="tooltip">{text}</span>
    </span>
  );
}
