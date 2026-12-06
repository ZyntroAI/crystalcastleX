import "./Drawer.css";

export default function Drawer({ open, onClose, side = "right", children }) {
  return (
    <>
      {open && <div className="drawer-overlay" onClick={onClose}></div>}
      <div className={`drawer drawer-${side} ${open ? "open" : ""}`}>
        {children}
      </div>
    </>
  );
}
