import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { fetchDemo } from "../api";
import ResultsPanel from "../components/ResultsPanel";

export default function Demo() {
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let mounted = true;
    fetchDemo()
      .then((data) => {
        if (mounted) setResult(data);
      })
      .catch(() => {
        if (mounted) setError("Unable to load the demo dataset.");
      });
    return () => {
      mounted = false;
    };
  }, []);

  return (
    <div className="page-shell">
      <div className="page-topbar">
        <Link className="text-link" to="/">
          ← Back home
        </Link>
      </div>
      <div className="banner">
        This is a pre-computed demonstration using synthetic UK river data.
      </div>
      {!result && !error && <div className="surface loading-panel">Loading demo results...</div>}
      {error && <div className="surface error-card">{error}</div>}
      {result && <ResultsPanel result={result} />}
      <div className="page-footer-link">
        <Link className="text-link" to="/run">
          Run with your own data →
        </Link>
      </div>
    </div>
  );
}

