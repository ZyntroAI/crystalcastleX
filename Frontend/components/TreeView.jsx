import { useState } from "react";
import "./TreeView.css";

function TreeNode({ node }) {
  const [open, setOpen] = useState(false);

  return (
    <div className="tree-node">
      <div className="tree-label" onClick={() => setOpen(!open)}>
        {node.children && <span>{open ? "▼" : "▶"}</span>}
        {node.label}
      </div>

      {open && node.children && (
        <div className="tree-children">
          {node.children.map((child, i) => (
            <TreeNode key={i} node={child} />
          ))}
        </div>
      )}
    </div>
  );
}

export default function TreeView({ data = [] }) {
  return (
    <div className="tree-view">
      {data.map((node, i) => (
        <TreeNode key={i} node={node} />
      ))}
    </div>
  );
}
