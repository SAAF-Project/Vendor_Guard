from models.finding import Finding


def aggregate_findings(findings: list[Finding]) -> list[Finding]:
    return findings


def compute_rag_scorecard(findings: list[Finding]) -> dict:
    """
    Returns the risk label and outcome counts for each returned framework.
    RAG logic:
      Red   — any Critical Gap or Partial, or any High Gap
      Amber — any other Gap or Partial
      Not Assessed — explicitly unassessed controls and no higher risk already found
      Green — all returned controls are Compliant or Not Applicable

    "critical" counts Critical Gaps and Partials; "high" counts High Gaps only.
    """
    scorecard: dict[str, dict] = {}

    for f in findings:
        if f.framework not in scorecard:
            scorecard[f.framework] = {"total": 0, "gaps": 0, "critical": 0, "high": 0, "partial": 0}

        s = scorecard[f.framework]
        s["total"] += 1

        if f.status == "Gap":
            s["gaps"] += 1
            if f.severity == "Critical":
                s["critical"] += 1
            elif f.severity == "High":
                s["high"] += 1
        elif f.status == "Partial":
            s["partial"] += 1
            if f.severity == "Critical":
                s["critical"] += 1
        elif f.status == "Not Assessed":
            s["not_assessed"] = s.get("not_assessed", 0) + 1

    for s in scorecard.values():
        if s["critical"] > 0 or s["high"] > 0:
            s["rag"] = "Red"
        elif s["gaps"] > 0 or s["partial"] > 0:
            s["rag"] = "Amber"
        elif s.get("not_assessed", 0) > 0:
            s["rag"] = "Not Assessed"
        else:
            s["rag"] = "Green"

    return scorecard
