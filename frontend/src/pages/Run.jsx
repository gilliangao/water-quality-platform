import { useState } from "react";
import { Link } from "react-router-dom";

import { runAssessment } from "../api";
import ResultsPanel from "../components/ResultsPanel";
import UploadForm from "../components/UploadForm";

export default function Run() {
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(payload) {
    setIsLoading(true);
    setError("");
    try {
      const response = await runAssessment(payload);
      setResult(response);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="page-shell">
      <div className="page-topbar">
        <Link className="text-link" to="/demo">
          ← Back to demo
        </Link>
      </div>
      <div className="run-layout">
        <div className="run-form-column">
          <UploadForm onSubmit={handleSubmit} isLoading={isLoading} />
        </div>
        <div className="run-results-column">
          {isLoading && <div className="surface loading-panel">Running model and preparing charts...</div>}
          {!isLoading && error && (
            <div className="surface error-card">
              <h3>Assessment failed</h3>
              <p>{error}</p>
              <button className="secondary-button" onClick={() => setError("")} type="button">
                Try again
              </button>
            </div>
          )}
          {!isLoading && !error && result && <ResultsPanel result={result} />}
          {!isLoading && !error && !result && (
            <div className="surface empty-state">
              <h3>Run the model with your own spill data</h3>
              <p>
                Upload a spill timeseries, review the defaults, and the assessment results will
                appear here.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

