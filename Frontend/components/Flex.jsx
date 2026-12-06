import "./Flex.css";

export default function Flex({
  direction = "row",
  justify = "flex-start",
  align = "stretch",
  gap = 12,
  children,
}) {
  return (
    <div
      className="flex"
      style={{
        flexDirection: direction,
        justifyContent: justify,
        alignItems: align,
        gap: `${gap}px`,
      }}
    >
      {children}
    </div>
  );
}
