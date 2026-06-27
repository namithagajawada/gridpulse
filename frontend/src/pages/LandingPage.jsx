import React from "react";
import ThemeToggle from "../components/ThemeToggle";

const FLOW = [
  ["01", "Ingest", "Meeting notes, transcripts, CRM updates, emails and tickets flow in from every channel."],
  ["02", "Reason", "Risk and opportunity agents weigh the situation against playbooks and account history."],
  ["03", "Recommend", "Ranked, confidence-scored next best actions, each with cited evidence."],
  ["04", "Learn", "Approved actions and their outcomes feed back in, sharpening future recommendations."],
];

const FEATURES = [
  ["Planner-orchestrated agents", "A Planner Agent routes work across specialized agents dynamically — add a new agent without rewriting the pipeline."],
  ["Explainable by design", "Every recommendation carries its evidence, reasoning and knowledge-base citations, not just a score."],
  ["Human-in-the-loop", "Approve, reject, modify or escalate — business users stay in control of every action."],
  ["Shared memory", "Interactions, knowledge, recommendations and outcomes live in one store every agent can read and write."],
  ["Continuous learning", "Outcomes feed a Learning Agent that tracks what's actually working, by category."],
  ["Reusable framework", "Swap the business domain, knowledge base or LLM provider without touching the orchestration core."],
];

function FlowVisual() {
  return (
    <div className="hero-visual">
      <div className="vh-label">Pipeline trace — live</div>
      <div className="trace-rail" style={{ flexWrap: "wrap" }}>
        {["Analyze", "Retrieve", "Context", "Risk", "Opportunity", "Reason", "Recommend", "Explain"].map((label, i) => (
          <React.Fragment key={label}>
            <div className="trace-node lit" style={{ animationDelay: `${i * 110}ms` }}>
              <div className="led" />
              <div className="trace-label">{label}</div>
            </div>
            {i < 7 && <div className="trace-wire lit" style={{ animationDelay: `${i * 110}ms` }} />}
          </React.Fragment>
        ))}
      </div>
      <div className="signal-grid" style={{ marginTop: 10 }}>
        <div className="signal-card risk">
          <div className="signal-type">Escalation Risk<span className="severity-tag severity-high">high</span></div>
          <div className="signal-evidence">Repeated unresolved ticket on Line 2 inverter.</div>
        </div>
        <div className="signal-card opportunity">
          <div className="signal-type">Expansion Opportunity</div>
          <div className="signal-evidence">Customer mentioned a second facility opening in Q3.</div>
        </div>
      </div>
    </div>
  );
}

export default function LandingPage({ onLaunch }) {
  return (
    <div className="landing">
      <ThemeToggle />
      <nav className="landing-nav">
        <div className="brand landing-nav-brand"><span className="dot" />GridPulse</div>
        <button className="btn-cta" onClick={onLaunch}>Launch dashboard →</button>
      </nav>

      <section className="hero">
        <div>
          <div className="eyebrow"><span className="dot" />Agentic Next Best Action Platform</div>
          <h1>Know the next best move for every account — <span className="accent">before</span> it costs you the deal.</h1>
          <p className="lede">
            GridPulse turns customer interactions and organizational knowledge into
            ranked, explainable, human-reviewed recommendations for B2B energy &amp;
            infrastructure accounts — built on a reusable, planner-orchestrated agent
            framework.
          </p>
          <div className="hero-cta-row">
            <button className="btn-cta" onClick={onLaunch}>Launch dashboard →</button>
          </div>
          <div className="hero-meta">
            <div>Agents<b>9</b></div>
            <div>Knowledge sources<b>6</b></div>
            <div>Setup cost<b>$0</b></div>
          </div>
        </div>
        <FlowVisual />
      </section>

      <section className="section-band">
        <h2>From raw interaction to reviewed action</h2>
        <p className="section-sub">
          Every interaction runs through the same explainable pipeline — no black
          box, every step inspectable.
        </p>
        <div className="flow-row">
          {FLOW.map(([num, title, body]) => (
            <div className="flow-step" key={num}>
              <div className="flow-num">{num}</div>
              <h3>{title}</h3>
              <p>{body}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="section-band">
        <h2>Built as a platform, not a script</h2>
        <p className="section-sub">
          Designed to be extended: new agents, new business domains, new LLM
          providers — without rewriting the core.
        </p>
        <div className="feature-grid">
          {FEATURES.map(([title, body]) => (
            <div className="feature-card" key={title}>
              <div className="ficon">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z" />
                </svg>
              </div>
              <h3>{title}</h3>
              <p>{body}</p>
            </div>
          ))}
        </div>
      </section>

      <footer className="landing-footer">
        <span>GridPulse — Agentic Next Best Action Platform</span>
        <span>Runs in mock mode with zero API key, or plug in Groq / Gemini / Ollama.</span>
      </footer>
    </div>
  );
}