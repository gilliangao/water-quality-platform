import Plot from "./PlotlyChart";

export default function BodChart({ bodProfile }) {
  const standard = bodProfile.bod_standard_mg_l ?? 5.0;

  return (
    <div className="chart-card">
      <Plot
        data={[
          {
            x: bodProfile.distances_m,
            y: bodProfile.bod_baseline_mg_l,
            type: "scatter",
            mode: "lines",
            name: "Baseline BOD",
            line: { color: "#63dcb4", width: 3 },
          },
          {
            x: bodProfile.distances_m,
            y: bodProfile.bod_cso_mg_l,
            type: "scatter",
            mode: "lines",
            name: "With CSO",
            line: { color: "#fb923c", width: 3 },
          },
          {
            x: bodProfile.distances_m,
            y: bodProfile.distances_m.map(() => standard),
            type: "scatter",
            mode: "lines",
            name: `BOD Standard (${standard} mg/L)`,
            line: { color: "#f8fafc", dash: "dash", width: 2 },
          },
        ]}
        layout={{
          paper_bgcolor: "rgba(0,0,0,0)",
          plot_bgcolor: "rgba(0,0,0,0)",
          font: { color: "#e8eaf0", family: '"DM Sans", sans-serif' },
          margin: { l: 48, r: 24, t: 64, b: 48 },
          title: "BOD Decay Downstream of CSO Discharge",
          xaxis: {
            title: "Distance downstream (m)",
            gridcolor: "rgba(255,255,255,0.06)",
          },
          yaxis: {
            title: "BOD (mg/L)",
            gridcolor: "rgba(255,255,255,0.06)",
          },
        }}
        config={{ displayModeBar: false, responsive: true }}
        useResizeHandler
        style={{ width: "100%", height: "100%" }}
      />
    </div>
  );
}

