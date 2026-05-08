import Papa from "papaparse";
import { startTransition, useEffect, useState } from "react";

import { pingApi } from "../api";

const DEFAULTS = {
  river_flow_stats: { Q10: 0.8, Q50: 2.1, Q90: 5.4, Q95: 8.2 },
  background_wq: {
    BOD_mg_l: 3.2,
    TAN_mg_l: 0.8,
    DO_mg_l: 9.5,
    temperature_c: 13.0,
    pH: 7.4,
  },
  cso_quality: { BOD_mg_l: 180, TAN_mg_l: 28, DO_mg_l: 1.5 },
  river_width_m: 10,
  river_slope: 0.001,
  fishery_type: "cyprinid",
};

const TEMPLATE_CSV = `datetime,flow_m3s
2020-01-15T06:00,0.12
2020-01-15T07:00,0.28
2020-01-15T08:00,0.31
2020-01-15T09:00,0.00
2020-02-09T18:00,0.15
2020-02-09T19:00,0.24
2020-03-21T02:00,0.19
2020-04-12T11:00,0.34
2020-05-18T21:00,0.11
2020-06-30T04:00,0.22
`;

function Field({ label, value, onChange, step = "any" }) {
  return (
    <label className="field">
      <span>{label}</span>
      <input type="number" value={value} step={step} onChange={onChange} />
    </label>
  );
}

export default function UploadForm({ onSubmit, isLoading }) {
  const [formData, setFormData] = useState(DEFAULTS);
  const [csvRows, setCsvRows] = useState([]);
  const [csvError, setCsvError] = useState("");
  const [apiReady, setApiReady] = useState(null);

  useEffect(() => {
    let mounted = true;
    pingApi().then((ready) => {
      if (mounted) setApiReady(ready);
    });
    return () => {
      mounted = false;
    };
  }, []);

  function updateSection(section, key, value) {
    setFormData((current) => ({
      ...current,
      [section]:
        typeof current[section] === "object"
          ? { ...current[section], [key]: value }
          : value,
    }));
  }

  function handleFileChange(event) {
    const file = event.target.files?.[0];
    if (!file) return;

    Papa.parse(file, {
      header: true,
      skipEmptyLines: true,
      complete: ({ data, meta }) => {
        const fields = meta.fields ?? [];
        if (!fields.includes("datetime") || !fields.includes("flow_m3s")) {
          setCsvError("CSV must contain 'datetime' and 'flow_m3s' columns.");
          setCsvRows([]);
          return;
        }

        const parsedRows = data
          .map((row) => ({
            datetime: row.datetime,
            flow_m3s: Number(row.flow_m3s),
          }))
          .filter((row) => row.datetime && Number.isFinite(row.flow_m3s));

        startTransition(() => {
          setCsvRows(parsedRows);
          setCsvError("");
        });
      },
      error: () => setCsvError("Unable to parse CSV file."),
    });
  }

  function handleDownloadTemplate() {
    const blob = new Blob([TEMPLATE_CSV], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "cso_spill_template.csv";
    link.click();
    URL.revokeObjectURL(url);
  }

  function handleSubmit(event) {
    event.preventDefault();
    if (!csvRows.length) {
      setCsvError("Upload a valid spill CSV before running the assessment.");
      return;
    }

    onSubmit({
      cso_spills: csvRows,
      river_flow_stats: formData.river_flow_stats,
      background_wq: formData.background_wq,
      cso_quality: formData.cso_quality,
      fishery_type: formData.fishery_type,
      river_width_m: Number(formData.river_width_m),
      river_slope: Number(formData.river_slope),
    });
  }

  return (
    <form className="surface upload-form" onSubmit={handleSubmit}>
      <div className="form-section">
        <div className="section-head">
          <h2>CSO Spill Timeseries (CSV)</h2>
          <button className="secondary-button" type="button" onClick={handleDownloadTemplate}>
            Download template CSV
          </button>
        </div>
        <p className="muted">Expected format: two columns, <code>datetime</code> and <code>flow_m3s</code>.</p>
        <pre className="csv-preview">{`datetime,flow_m3s
2020-01-15T06:00,0.12
2020-01-15T07:00,0.28
2020-01-15T08:00,0.31`}</pre>
        <input type="file" accept=".csv,text/csv" onChange={handleFileChange} />
        {csvRows.length > 0 && <p className="status-pass">{csvRows.length} spill rows ready.</p>}
        {csvError && <p className="status-warn">{csvError}</p>}
      </div>

      <div className="form-section">
        <h2>River flow statistics (m³/s)</h2>
        <div className="field-grid">
          <Field label="Q10 (low flow)" value={formData.river_flow_stats.Q10} onChange={(e) => updateSection("river_flow_stats", "Q10", Number(e.target.value))} />
          <Field label="Q50 (median)" value={formData.river_flow_stats.Q50} onChange={(e) => updateSection("river_flow_stats", "Q50", Number(e.target.value))} />
          <Field label="Q90 (high)" value={formData.river_flow_stats.Q90} onChange={(e) => updateSection("river_flow_stats", "Q90", Number(e.target.value))} />
          <Field label="Q95" value={formData.river_flow_stats.Q95} onChange={(e) => updateSection("river_flow_stats", "Q95", Number(e.target.value))} />
        </div>
      </div>

      <div className="form-section">
        <h2>Background water quality (upstream)</h2>
        <div className="field-grid">
          <Field label="BOD (mg/L)" value={formData.background_wq.BOD_mg_l} onChange={(e) => updateSection("background_wq", "BOD_mg_l", Number(e.target.value))} />
          <Field label="TAN (mg/L)" value={formData.background_wq.TAN_mg_l} onChange={(e) => updateSection("background_wq", "TAN_mg_l", Number(e.target.value))} />
          <Field label="DO (mg/L)" value={formData.background_wq.DO_mg_l} onChange={(e) => updateSection("background_wq", "DO_mg_l", Number(e.target.value))} />
          <Field label="Temperature (°C)" value={formData.background_wq.temperature_c} onChange={(e) => updateSection("background_wq", "temperature_c", Number(e.target.value))} />
          <Field label="pH" value={formData.background_wq.pH} onChange={(e) => updateSection("background_wq", "pH", Number(e.target.value))} />
        </div>
      </div>

      <div className="form-section">
        <h2>CSO discharge quality</h2>
        <div className="field-grid">
          <Field label="BOD (mg/L)" value={formData.cso_quality.BOD_mg_l} onChange={(e) => updateSection("cso_quality", "BOD_mg_l", Number(e.target.value))} />
          <Field label="TAN (mg/L)" value={formData.cso_quality.TAN_mg_l} onChange={(e) => updateSection("cso_quality", "TAN_mg_l", Number(e.target.value))} />
          <Field label="DO (mg/L)" value={formData.cso_quality.DO_mg_l} onChange={(e) => updateSection("cso_quality", "DO_mg_l", Number(e.target.value))} />
        </div>
      </div>

      <div className="form-section">
        <h2>River geometry</h2>
        <div className="field-grid">
          <Field label="Width (m)" value={formData.river_width_m} onChange={(e) => updateSection("river_width_m", null, Number(e.target.value))} />
          <Field label="Slope" value={formData.river_slope} onChange={(e) => updateSection("river_slope", null, Number(e.target.value))} step="0.0001" />
        </div>
      </div>

      <div className="form-section">
        <h2>Fishery type</h2>
        <div className="radio-row">
          <label>
            <input
              checked={formData.fishery_type === "cyprinid"}
              onChange={() => updateSection("fishery_type", null, "cyprinid")}
              type="radio"
            />
            Cyprinid
          </label>
          <label>
            <input
              checked={formData.fishery_type === "salmonid"}
              onChange={() => updateSection("fishery_type", null, "salmonid")}
              type="radio"
            />
            Salmonid
          </label>
        </div>
      </div>

      <div className="form-section">
        <button className="primary-button" type="submit" disabled={isLoading}>
          {isLoading ? "Running 1000 simulations..." : "Run Assessment"}
        </button>
        {isLoading && <div className="spinner" aria-hidden="true" />}
      </div>

      <div className="api-status">
        {apiReady === null && "Checking API status..."}
        {apiReady === true && "● API ready"}
        {apiReady === false && "⚡ API warming up — first run may take ~30 seconds"}
      </div>
    </form>
  );
}

