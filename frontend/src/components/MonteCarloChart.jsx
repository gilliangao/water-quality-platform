import Plot from "./PlotlyChart";

export default function MonteCarloChart({ monteCarlo }) {
  const barColors = monteCarlo.bins.map((bin) =>
    bin > monteCarlo.standard_line ? "#63dcb4" : "#ef4444"
  );
  const maxCount = Math.max(...monteCarlo.counts);

  return (
    <div className="chart-card">
      <Plot
        data={[
          {
            x: monteCarlo.bins,
            y: monteCarlo.counts,
            type: "bar",
            marker: { color: barColors },
            name: "DO distribution",
          },
        ]}
        layout={{
          paper_bgcolor: "rgba(0,0,0,0)",
          plot_bgcolor: "rgba(0,0,0,0)",
          font: { color: "#e8eaf0", family: '"DM Sans", sans-serif' },
          margin: { l: 48, r: 24, t: 84, b: 72 },
          title: {
            text: "Distribution of 99th Percentile DO — 1000 Monte Carlo Runs<br><sup>Bars left of the standard line = regulatory risk</sup>",
          },
          xaxis: {
            title: "DO at assessment point (mg/L)",
            gridcolor: "rgba(255,255,255,0.06)",
          },
          yaxis: {
            title: "Count",
            gridcolor: "rgba(255,255,255,0.06)",
          },
          shapes: [
            {
              type: "line",
              x0: monteCarlo.standard_line,
              x1: monteCarlo.standard_line,
              y0: 0,
              y1: maxCount,
              line: { color: "#f8fafc", dash: "dash", width: 2 },
            },
            ...["p10", "p50", "p90"].map((key, index) => ({
              type: "line",
              x0: monteCarlo[key],
              x1: monteCarlo[key],
              y0: 0,
              y1: maxCount * (0.8 - index * 0.1),
              line: {
                color: ["#60a5fa", "#f59e0b", "#22c55e"][index],
                dash: "dot",
                width: 2,
              },
            })),
          ],
          annotations: [
            {
              x: monteCarlo.standard_line,
              y: maxCount,
              text: `Standard (${monteCarlo.standard_line} mg/L)`,
              showarrow: false,
              yshift: 12,
            },
            ...["p10", "p50", "p90"].map((key) => ({
              x: monteCarlo[key],
              y: maxCount * 0.72,
              text: `${key.toUpperCase()}: ${monteCarlo[key]}`,
              showarrow: false,
            })),
          ],
        }}
        config={{ displayModeBar: false, responsive: true }}
        useResizeHandler
        style={{ width: "100%", height: "100%" }}
      />
    </div>
  );
}

