import "./Avatar.css";

export default function Avatar({ src, alt, size = 40 }) {
  return (
    <img
      className="avatar"
      src={src}
      alt={alt}
      style={{ width: size, height: size }}
    />
  );
}
