import { useState } from "react";
import "./Tabs.css";

export default function Tabs({ tabs = [] }) {
  const [active, setActive] = useState(0);

  return (
    <div className="tabs">
      <div className="tab-list">
        {tabs.map((tab, index) => (
          <button
            key={tab.label}
            className={`tab-btn ${active === index ? "active" : ""}`}
            onClick={() => setActive(index)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <div className="tab-panel">{tabs[active].content}</div>
    </div>
  );
}
