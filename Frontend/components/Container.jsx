import "./Container.css";

export default function Container({ maxWidth = 1200, padding = 20, children }) {
  return (
    <div
      className="container"
      style={{
        maxWidth: `${maxWidth}px`,
        padding: `${padding}px`,
      }}
    >
      {children}
    </div>
  );
}
