import "./Stepper.css";

export default function Stepper({ steps = [], active }) {
  return (
    <div className="stepper">
      {steps.map((step, i) => (
        <div key={i} className={`step ${i === active ? "active" : ""}`}>
          <div className="step-number">{i + 1}</div>
          <div className="step-label">{step}</div>
        </div>
      ))}
    </div>
  );
}
