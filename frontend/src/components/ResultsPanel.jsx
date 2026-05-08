import BodChart from "./BodChart";
import DoSagChart from "./DoSagChart";
import ImpactBadge from "./ImpactBadge";
import MonteCarloChart from "./MonteCarloChart";
import RegulatoryTable from "./RegulatoryTable";

function buildPlainEnglish(result) {
  const doProfile = result.chart_data.do_profile;
  const minDo = Math.min(...doProfile.do_cso_mg_l);
  const fishery = result.model_info.fishery_type;
  const standard = doProfile.do_standard_mg_l;
  const relation = minDo >= standard ? "above" : "below";
  return `The CSO discharge reduces dissolved oxygen at the critical point to ${minDo.toFixed(
    1
  )} mg/L, which is ${relation} the ${fishery.toLowerCase()} standard of ${standard} mg/L. ${result.fis_assessment.events_per_year} acute stress events were detected per year, and the overall impact class is ${result.impact_class.toLowerCase()}.`;
}

export default function ResultsPanel({ result }) {
  return (
    <div className="results-stack">
      <section className="surface">
        <ImpactBadge impactClass={result.impact_class} />
        <p className="summary-text">{result.summary}</p>
      </section>

      <DoSagChart doProfile={result.chart_data.do_profile} />
      <BodChart bodProfile={result.chart_data.bod_profile} />
      <MonteCarloChart monteCarlo={result.chart_data.monte_carlo} />
      <RegulatoryTable
        p99Assessment={result.p99_assessment}
        fisAssessment={result.fis_assessment}
      />

      <section className="surface explanation-card">
        <h3>What this means</h3>
        <p>{buildPlainEnglish(result)}</p>
      </section>
    </div>
  );
}
