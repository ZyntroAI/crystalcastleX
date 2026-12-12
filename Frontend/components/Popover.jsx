import { useState, useRef, useEffect } from "react";
import "./Popover.css";

export default function Popover({ trigger, content }) {
  const [open, setOpen] = useState(false);
  const ref = useRef();

  useEffect(() => {
    function handleClick(e) {
      if (ref.current && !ref.current.contains(e.target)) {
        setOpen(false);
      }
    }
    document.addEventListener("click", handleClick);
    return () => document.removeEventListener("click", handleClick);
  }, []);

  return (
    <div className="popover-wrapper" ref={ref}>
      <span onClick={() => setOpen(!open)}>{trigger}</span>
      {open && <div className="popover-content">{content}</div>}
    </div>
  );
}
