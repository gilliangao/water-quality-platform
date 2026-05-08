import Plot from "./PlotlyChart";

const layoutBase = {
  paper_bgcolor: "rgba(0,0,0,0)",
  plot_bgcolor: "rgba(0,0,0,0)",
  font: { color: "#e8eaf0", family: '"DM Sans", sans-serif' },
  margin: { l: 48, r: 24, t: 64, b: 48 },
  xaxis: {
    title: "Distance downstream (m)",
    gridcolor: "rgba(255,255,255,0.06)",
    zerolinecolor: "rgba(255,255,255,0.06)",
  },
  yaxis: {
    title: "DO (mg/L)",
    gridcolor: "rgba(255,255,255,0.06)",
    range: [0, 12],
  },
};

export default function DoSagChart({ doProfile }) {
  const distances = doProfile.distances_m;
  const standard = doProfile.do_standard_mg_l;

  return (
    <div className="chart-card">
      <Plot
        data={[
          {
            x: distances,
            y: doProfile.do_baseline_mg_l,
            type: "scatter",
            mode: "lines",
            name: "Baseline DO",
            line: { color: "#63dcb4", width: 3 },
          },
          {
            x: distances,
            y: doProfile.do_cso_mg_l,
            type: "scatter",
            mode: "lines",
            name: "With CSO discharge",
            line: { color: "#f59e0b", width: 3 },
          },
          {
            x: distances,
            y: distances.map(() => standard),
            type: "scatter",
            mode: "lines",
            name: `DO Standard (${standard} mg/L)`,
            line: { color: "#f8fafc", width: 2, dash: "dash" },
          },
        ]}
        layout={{
          ...layoutBase,
          title: "Dissolved Oxygen Downstream of CSO Discharge",
          shapes: [
            {
              type: "rect",
              x0: Math.min(...distances),
              x1: Math.max(...distances),
              y0: 0,
              y1: standard,
              fillcolor: "rgba(239,68,68,0.10)",
              line: { width: 0 },
              layer: "below",
            },
            {
              type: "line",
              x0: doProfile.critical_distance_m,
              x1: doProfile.critical_distance_m,
              y0: 0,
              y1: 12,
              line: { color: "#ef4444", dash: "dash", width: 2 },
            },
            {
              type: "line",
              x0: doProfile.recovery_distance_m,
              x1: doProfile.recovery_distance_m,
              y0: 0,
              y1: 12,
              line: { color: "#22c55e", dash: "dash", width: 2 },
            },
          ],
          annotations: [
            {
              x: doProfile.critical_distance_m,
              y: 11.3,
              text: "Critical point",
              showarrow: false,
              font: { color: "#fca5a5" },
            },
            {
              x: doProfile.recovery_distance_m,
              y: 10.4,
              text: "Recovery",
              showarrow: false,
              font: { color: "#86efac" },
            },
          ],
        }}
        config={{ displayModeBar: false, responsive: true }}
        useResizeHandler
        style={{ width: "100%", height: "100%" }}
      />
    </div>
  );
}

