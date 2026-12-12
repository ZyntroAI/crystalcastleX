import "./Divider.css";

export default function Divider({ thickness = 1, color = "#ddd", margin = 16 }) {
  return (
    <hr
      className="divider"
      style={{
        borderTop: `${thickness}px solid ${color}`,
        margin: `${margin}px 0`,
      }}
    />
  );
}
