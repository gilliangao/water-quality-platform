import { Link } from "react-router-dom";

const COMPETENCIES = ["A1", "A2", "A3", "B2", "C1", "C2", "D1"];

export default function Home() {
  return (
    <div className="page-shell">
      <section className="hero">
        <div className="hero-copy">
          <p className="hero-meta">
            Open source · Built on UK UPM methodology · SOAF aligned
          </p>
          <h1>River Water Quality Assessment</h1>
          <p className="hero-subtitle">
            UPM-based CSO impact modelling for SOAF compliance
          </p>
          <p className="hero-body">
            This platform turns overflow spill records and river quality assumptions into a
            defensible ecological risk assessment. It combines process-based simulation with
            regulatory reporting so a reviewer can see both the science and the investment case.
          </p>
          <p className="hero-body">
            The focus is the UK storm overflow context: BOD decay, dissolved oxygen sag, ammonia
            toxicity, and intermittent stress events that matter under Environment Agency-style
            screening and option appraisal.
          </p>
          <div className="hero-actions">
            <Link className="primary-button" to="/demo">
              View live demo →
            </Link>
            <Link className="secondary-button" to="/run">
              Run with your data →
            </Link>
          </div>
        </div>
        <div className="hero-panel surface">
          <div className="stat-card">
            <span>Methodology</span>
            <strong>UPM v2 + SOAF</strong>
          </div>
          <div className="stat-card">
            <span>Outputs</span>
            <strong>DO, BOD, NH3, FIS</strong>
          </div>
          <div className="stat-card">
            <span>Decision framing</span>
            <strong>Low → Severe impact</strong>
          </div>
        </div>
      </section>

      <section className="three-col">
        <article className="surface">
          <h2>River Process Simulation</h2>
          <p>
            Models BOD decay, ammonia transformation, and dissolved oxygen depletion and recovery
            downstream of CSO discharge points using Streeter-Phelps equations.
          </p>
        </article>
        <article className="surface">
          <h2>Regulatory Assessment</h2>
          <p>
            Implements both 99th percentile chronic standards and Fundamental Intermittent
            Standards (FIS) for acute ecological stress, aligned with Environment Agency SOAF
            guidance.
          </p>
        </article>
        <article className="surface">
          <h2>Investment Decision Support</h2>
          <p>
            Classifies environmental impact Low → Severe and quantifies the exceedance frequency
            increase, enabling defensible investment decisions for CSO mitigation.
          </p>
        </article>
      </section>

      <section className="surface competencies">
        <h2>Competencies demonstrated</h2>
        <div className="chip-row">
          {COMPETENCIES.map((chip) => (
            <span className="chip" key={chip}>
              {chip}
            </span>
          ))}
        </div>
        <p className="muted">
          A1–A3 cover environmental systems understanding and quantitative assessment. B2 and C1–C2
          show analytical modelling, evidence-led reporting, and regulatory interpretation. D1
          reflects professional judgement applied to public-interest infrastructure decisions.
        </p>
      </section>

      <section className="surface github-card">
        <div>
          <h2>GitHub repository</h2>
          <p>View source, methodology notes, and synthetic data →</p>
        </div>
        <a
          className="secondary-button"
          href="https://github.com/gilliangao/water-quality-platform"
          target="_blank"
          rel="noreferrer"
        >
          github.com/gilliangao/water-quality-platform
        </a>
      </section>
    </div>
  );
}
