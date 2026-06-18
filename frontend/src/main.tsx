import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { Activity, BriefcaseBusiness, FileText, Mail, Settings, Users, Workflow } from "lucide-react";
import "./styles.css";

type WorkflowResult = {
  job: {
    title: string;
    company: string;
    location?: string;
    remote_policy?: string;
    required_skills: string[];
    description: string;
  };
  fit_score: {
    score: number;
    matching_skills: string[];
    missing_skills: string[];
    strong_resume_evidence: string[];
    estimated_application_priority: string;
    suggested_resume_angle: string;
  };
  resume: {
    output_tex_path: string;
    diff_summary: string[];
    truth_check_flags: string[];
  };
  people: Array<{
    title: string;
    linkedin_url: string;
    reason_to_contact: string;
    recommended_outreach_type: string;
  }>;
  outreach: Array<{
    linkedin_messages: Record<string, string>;
    cold_emails: Record<string, string>;
  }>;
};

const apiBase = import.meta.env.VITE_API_BASE ?? "http://localhost:8000/api";

function Badge({ children }: { children: React.ReactNode }) {
  return <span className="rounded border border-line bg-white px-2 py-1 text-xs text-slate-700">{children}</span>;
}

function Section({ title, icon, children }: { title: string; icon: React.ReactNode; children: React.ReactNode }) {
  return (
    <section className="border-b border-line bg-white">
      <div className="mx-auto max-w-7xl px-6 py-5">
        <div className="mb-4 flex items-center gap-2 text-sm font-semibold text-slate-900">
          {icon}
          <h2>{title}</h2>
        </div>
        {children}
      </div>
    </section>
  );
}

function App() {
  const [data, setData] = useState<WorkflowResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function runWorkflow() {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`${apiBase}/workflow/demo`, { method: "POST" });
      if (!response.ok) throw new Error(`API returned ${response.status}`);
      setData(await response.json());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    runWorkflow();
  }, []);

  return (
    <main className="min-h-screen bg-slate-50 text-ink">
      <header className="border-b border-line bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div>
            <h1 className="text-xl font-semibold">Job Application Agent</h1>
            <p className="text-sm text-slate-600">Human-approved workflow for discovery, fit, resume tailoring, and outreach.</p>
          </div>
          <button onClick={runWorkflow} className="rounded border border-slate-900 bg-slate-900 px-4 py-2 text-sm font-medium text-white" disabled={loading}>
            {loading ? "Running..." : "Run Demo Workflow"}
          </button>
        </div>
      </header>

      {error && <div className="mx-auto max-w-7xl px-6 py-3 text-sm text-red-700">{error}</div>}

      <nav className="border-b border-line bg-white">
        <div className="mx-auto flex max-w-7xl gap-4 overflow-x-auto px-6 py-3 text-sm text-slate-600">
          {["Dashboard", "Jobs", "Job Detail", "Resume Tailor", "Outreach Workspace", "Contacts / People", "Settings", "Agent Run Logs"].map((item) => (
            <span key={item} className="whitespace-nowrap">{item}</span>
          ))}
        </div>
      </nav>

      {!data ? (
        <div className="mx-auto max-w-7xl px-6 py-10 text-sm text-slate-600">Loading demo workspace...</div>
      ) : (
        <>
          <Section title="Dashboard" icon={<Activity size={16} />}>
            <div className="grid gap-3 md:grid-cols-4">
              <Metric label="Fit Score" value={`${data.fit_score.score}/100`} />
              <Metric label="Priority" value={data.fit_score.estimated_application_priority} />
              <Metric label="Contacts" value={String(data.people.length)} />
              <Metric label="Approval" value="Pending" />
            </div>
          </Section>

          <Section title="Jobs" icon={<BriefcaseBusiness size={16} />}>
            <div className="grid gap-4 lg:grid-cols-[1fr_2fr]">
              <div className="rounded border border-line bg-slate-50 p-4">
                <h3 className="font-semibold">{data.job.title}</h3>
                <p className="text-sm text-slate-600">{data.job.company} · {data.job.location} · {data.job.remote_policy}</p>
                <div className="mt-3 flex flex-wrap gap-2">{data.job.required_skills.map((s) => <Badge key={s}>{s}</Badge>)}</div>
              </div>
              <div className="text-sm leading-6 text-slate-700">{data.job.description}</div>
            </div>
          </Section>

          <Section title="Job Detail" icon={<Workflow size={16} />}>
            <div className="grid gap-4 md:grid-cols-2">
              <Panel title="Matched Resume Evidence" items={data.fit_score.strong_resume_evidence} />
              <Panel title="Resume Angle" items={[data.fit_score.suggested_resume_angle]} />
              <Panel title="Matching Skills" items={data.fit_score.matching_skills} />
              <Panel title="Missing Skills" items={data.fit_score.missing_skills} />
            </div>
          </Section>

          <Section title="Resume Tailor" icon={<FileText size={16} />}>
            <p className="text-sm text-slate-700">Generated: {data.resume.output_tex_path}</p>
            <Panel title="Diff Summary" items={data.resume.diff_summary} />
            <Panel title="Truth Checker Flags" items={data.resume.truth_check_flags.length ? data.resume.truth_check_flags : ["No deterministic flags. Human approval still required."]} />
          </Section>

          <Section title="Outreach Workspace" icon={<Mail size={16} />}>
            <div className="grid gap-4 md:grid-cols-3">
              {data.outreach.map((bundle, index) => (
                <div key={index} className="rounded border border-line bg-slate-50 p-4">
                  <h3 className="mb-2 text-sm font-semibold">Message Set {index + 1}</h3>
                  {Object.entries(bundle.linkedin_messages).map(([key, value]) => (
                    <p key={key} className="mb-3 text-sm text-slate-700"><strong>{key}:</strong> {value}</p>
                  ))}
                </div>
              ))}
            </div>
          </Section>

          <Section title="Contacts / People" icon={<Users size={16} />}>
            <div className="grid gap-3 md:grid-cols-2">
              {data.people.map((person) => (
                <a key={person.linkedin_url} className="rounded border border-line bg-slate-50 p-4 text-sm" href={person.linkedin_url} target="_blank" rel="noreferrer">
                  <div className="font-semibold">{person.title}</div>
                  <div className="text-slate-600">{person.reason_to_contact}</div>
                </a>
              ))}
            </div>
          </Section>

          <Section title="Settings" icon={<Settings size={16} />}>
            <div className="grid gap-3 text-sm md:grid-cols-3">
              <Metric label="LLM Provider" value="mock/OpenAI/Anthropic" />
              <Metric label="Resume Path" value="data/resume.tex" />
              <Metric label="Voice Path" value="voice/example.md" />
            </div>
          </Section>
        </>
      )}
    </main>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded border border-line bg-slate-50 p-4">
      <div className="text-xs uppercase tracking-wide text-slate-500">{label}</div>
      <div className="mt-1 text-lg font-semibold">{value}</div>
    </div>
  );
}

function Panel({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="mt-4 rounded border border-line bg-slate-50 p-4">
      <h3 className="mb-2 text-sm font-semibold">{title}</h3>
      <ul className="space-y-2 text-sm text-slate-700">
        {items.map((item, index) => <li key={`${item}-${index}`}>{item}</li>)}
      </ul>
    </div>
  );
}

createRoot(document.getElementById("root")!).render(<App />);

