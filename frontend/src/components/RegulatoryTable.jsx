function statusCell(ok, passText, failText = "Fail") {
  return (
    <span className={ok ? "status-pass" : "status-warn"}>
      {ok ? `✓ ${passText}` : `✗ ${failText}`}
    </span>
  );
}

export default function RegulatoryTable({ p99Assessment, fisAssessment }) {
  const doPass = !p99Assessment.DO.exceedance;
  const nh3Pass = !p99Assessment.NH3.exceedance;
  const eventPass = fisAssessment.events_per_year <= 3;
  const meanPass = fisAssessment.mean_duration_hours <= 6;
  const maxPass = fisAssessment.max_duration_hours <= 24;

  return (
    <div className="surface regulatory-card">
      <div>
        <h3>99th Percentile Standards</h3>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Parameter</th>
                <th>99th %ile Value</th>
                <th>Standard</th>
                <th>Margin</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>DO (mg/L)</td>
                <td>{p99Assessment.DO.p99_value}</td>
                <td>{p99Assessment.DO.standard}</td>
                <td>{p99Assessment.DO.margin > 0 ? "+" : ""}{p99Assessment.DO.margin}</td>
                <td>{statusCell(doPass, "Pass")}</td>
              </tr>
              <tr>
                <td>NH3 (mg/L)</td>
                <td>{p99Assessment.NH3.p99_value}</td>
                <td>{p99Assessment.NH3.standard}</td>
                <td>{p99Assessment.NH3.margin > 0 ? "+" : ""}{p99Assessment.NH3.margin}</td>
                <td>{statusCell(nh3Pass, "Pass")}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div>
        <h3>FIS Assessment</h3>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Metric</th>
                <th>Result</th>
                <th>Standard</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Events per year</td>
                <td>{fisAssessment.events_per_year}</td>
                <td>{"≤ 3"}</td>
                <td>{statusCell(eventPass, "Pass", "Marginal")}</td>
              </tr>
              <tr>
                <td>Mean event duration</td>
                <td>{fisAssessment.mean_duration_hours} hrs</td>
                <td>{"≤ 6 hrs"}</td>
                <td>{statusCell(meanPass, "Pass")}</td>
              </tr>
              <tr>
                <td>Max event duration</td>
                <td>{fisAssessment.max_duration_hours} hrs</td>
                <td>{"≤ 24 hrs"}</td>
                <td>{statusCell(maxPass, "Pass")}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

