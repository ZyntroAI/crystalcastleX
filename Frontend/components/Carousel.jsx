import { useState } from "react";
import "./Carousel.css";

export default function Carousel({ items = [] }) {
  const [index, setIndex] = useState(0);

  function prev() {
    setIndex((i) => (i === 0 ? items.length - 1 : i - 1));
  }

  function next() {
    setIndex((i) => (i === items.length - 1 ? 0 : i + 1));
  }

  return (
    <div className="carousel">
      <button className="carousel-btn" onClick={prev}>‹</button>
      <div className="carousel-item">{items[index]}</div>
      <button className="carousel-btn" onClick={next}>›</button>
    </div>
  );
}
