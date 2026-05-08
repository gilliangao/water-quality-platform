const badgeStyles = {
  Low: {
    background: "#052e16",
    color: "#4ade80",
    borderColor: "#166534",
  },
  Moderate: {
    background: "#451a03",
    color: "#fb923c",
    borderColor: "#9a3412",
  },
  Significant: {
    background: "#431407",
    color: "#f97316",
    borderColor: "#c2410c",
  },
  Severe: {
    background: "#450a0a",
    color: "#f87171",
    borderColor: "#991b1b",
  },
};

export default function ImpactBadge({ impactClass }) {
  const palette = badgeStyles[impactClass] ?? badgeStyles.Moderate;
  return (
    <div
      className="impact-badge"
      style={{
        background: palette.background,
        color: palette.color,
        borderColor: palette.borderColor,
      }}
    >
      {impactClass} Impact
    </div>
  );
}
