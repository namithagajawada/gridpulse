import React from "react";

const LABELS = {
  InteractionAnalysisAgent: "Analyze\nInteraction",
  KnowledgeRetrievalAgent: "Retrieve\nKnowledge",
  ContextEngine: "Build\nContext",
  RiskAgent: "Detect\nRisk",
  OpportunityAgent: "Detect\nOpportunity",
  ReasoningAgent: "Reason",
  RecommendationAgent: "Recommend",
  ExplainabilityAgent: "Explain",
};

export default function PipelineTrace({ trace }) {
  if (!trace || trace.length === 0) return null;
  return (
    <div className="trace-rail">
      {trace.map((step, i) => {
        const label = LABELS[step.agent] || step.agent;
        return (
          <React.Fragment key={i}>
            <div
              className="trace-node lit"
              style={{ animationDelay: `${i * 90}ms` }}
            >
              <div className="led" />
              <div className="trace-label">
                {label.split("\n").map((l, j) => <div key={j}>{l}</div>)}
              </div>
            </div>
            {i < trace.length - 1 && (
              <div className="trace-wire lit" style={{ animationDelay: `${i * 90}ms` }} />
            )}
          </React.Fragment>
        );
      })}
    </div>
  );
}