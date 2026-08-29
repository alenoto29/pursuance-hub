'use client';

import { useEffect, useState } from 'react';

const concepts = [
  { number: '01', label: 'BLACKBOX', mode: 'dark' },
  { number: '02', label: 'EVIDENCE ATLAS', mode: 'atlas' },
  { number: '03', label: 'FAILURE MUSEUM', mode: 'museum' },
  { number: '04', label: 'FIELD FILE', mode: 'field' },
  { number: '05', label: 'HUMAN / LOOP', mode: 'human' },
];

type SwitcherProps = {
  active: number;
  setActive: (index: number) => void;
};

function Switcher({ active, setActive }: SwitcherProps) {
  return (
    <nav className="lab-nav" aria-label="Portfolio concepts">
      <button
        className="monogram"
        type="button"
        onClick={() => setActive(0)}
        aria-label="Alessandro Noto home"
      >
        AN<span>°</span>
      </button>
      <div className="concept-tabs">
        {concepts.map((concept, index) => (
          <button
            className={
              index === active ? 'concept-tab is-active' : 'concept-tab'
            }
            key={concept.number}
            type="button"
            onClick={() => setActive(index)}
            aria-pressed={index === active}
          >
            <span>{concept.number}</span>
            {concept.label}
          </button>
        ))}
      </div>
      <span className="build-status">
        <i /> FIVE PROTOTYPES
      </span>
    </nav>
  );
}

function NextConcept({
  index,
  setActive,
}: {
  index: number;
  setActive: (index: number) => void;
}) {
  const next = (index + 1) % concepts.length;
  return (
    <button
      className="next-concept"
      type="button"
      onClick={() => setActive(next)}
    >
      NEXT EXPERIMENT
      <span>{concepts[next].number} ↗</span>
    </button>
  );
}

function Blackbox({ setActive }: { setActive: (index: number) => void }) {
  return (
    <section className="blackbox">
      <div className="bb-grid" aria-hidden="true" />
      <header className="bb-hero">
        <p className="eyebrow">AI SYSTEMS BUILDER · BARCELONA · 41.3874° N</p>
        <h1>
          I MAKE AI
          <br />
          <em>ANSWER</em> TO
          <br />
          REALITY.
        </h1>
        <div className="hero-side-note">
          <span>NOT A PROMPT PORTFOLIO</span>
          <p>
            Systems with gates, baselines, failure modes and a reason to exist.
          </p>
        </div>
      </header>

      <div className="bb-manifesto">
        <div className="manifesto-index">/00</div>
        <p>
          I started in marketing, where messy human problems hide behind clean
          dashboards. Now I build the machinery underneath: agents, pipelines
          and decision systems that can be tested before they are trusted.
        </p>
        <a href="#bb-proof">
          RUN THE EVIDENCE <span>↘</span>
        </a>
      </div>

      <section
        className="proof-console"
        id="bb-proof"
        aria-labelledby="proof-title"
      >
        <div className="console-head">
          <span id="proof-title">LIVE / EVIDENCE CONSOLE</span>
          <span>NO CLAIM WITHOUT A TRACE</span>
        </div>
        <article className="console-lead">
          <div className="signal">SYSTEM_01</div>
          <p className="console-kicker">PROBABILISTIC ENERGY FORECASTING</p>
          <h2>Can the model beat the dumb baseline?</h2>
          <p className="console-copy">
            A weekly forecasting pipeline with quantile predictions, conformal
            intervals, walk-forward testing and a release gate against
            seasonal-naive.
          </p>
          <div className="metrics">
            <div>
              <strong>52</strong>
              <span>BACKTEST ORIGINS</span>
            </div>
            <div>
              <strong>61</strong>
              <span>AUTOMATED TESTS</span>
            </div>
            <div>
              <strong>P10—P90</strong>
              <span>UNCERTAINTY, SHOWN</span>
            </div>
          </div>
        </article>
        <div className="console-log" aria-label="System principles">
          <p>
            <span>09:31:04</span> baseline_gate <b>PASS</b>
          </p>
          <p>
            <span>09:31:05</span> interval_coverage <b>CHECKED</b>
          </p>
          <p>
            <span>09:31:06</span> forecast_archive <b>IMMUTABLE</b>
          </p>
          <p>
            <span>09:31:07</span> human_decision <b>REQUIRED</b>
          </p>
        </div>
      </section>

      <div className="bb-end">
        <p>BUILD USEFUL MACHINES.</p>
        <NextConcept index={0} setActive={setActive} />
      </div>
    </section>
  );
}

function EvidenceAtlas({ setActive }: { setActive: (index: number) => void }) {
  const signals = [
    {
      id: 'A',
      title: 'Forecast / truth',
      metric: '52',
      note: 'walk-forward origins',
      className: 'node-a',
    },
    {
      id: 'B',
      title: 'Text / signal',
      metric: '1,936',
      note: 'transcripts processed',
      className: 'node-b',
    },
    {
      id: 'C',
      title: 'Entity / relation',
      metric: '418',
      note: 'suppliers resolved',
      className: 'node-c',
    },
    {
      id: 'D',
      title: 'Input / trust',
      metric: '0.90',
      note: 'confidence gate',
      className: 'node-d',
    },
  ];

  return (
    <section className="atlas">
      <header className="atlas-head">
        <span>PLATE № 02 · PROFESSIONAL CARTOGRAPHY</span>
        <span>ALN / BCN / 2026</span>
      </header>
      <div className="atlas-title-row">
        <p>A map of what exists — not what I claim to be.</p>
        <h1>
          THE EVIDENCE
          <br />
          <i>ATLAS</i>
        </h1>
      </div>

      <div className="atlas-map" aria-label="Map of verified work">
        <div className="atlas-orbit orbit-one" aria-hidden="true" />
        <div className="atlas-orbit orbit-two" aria-hidden="true" />
        <div className="atlas-core">
          <small>SUBJECT</small>
          <strong>
            ALESSANDRO
            <br />
            NOTO
          </strong>
          <span>BUSINESS ⇄ SYSTEMS</span>
        </div>
        {signals.map((signal) => (
          <article className={'atlas-node ' + signal.className} key={signal.id}>
            <span>{signal.id}</span>
            <p>{signal.title}</p>
            <strong>{signal.metric}</strong>
            <small>{signal.note}</small>
          </article>
        ))}
        <p className="axis-label axis-x">REPEATABILITY →</p>
        <p className="axis-label axis-y">CONSEQUENCE →</p>
      </div>

      <div className="atlas-legend">
        <div>
          <span>METHOD / 01</span>
          <h2>Find the border where judgment becomes repeatable.</h2>
        </div>
        <div>
          <span>METHOD / 02</span>
          <h2>Keep critical numbers outside the language model.</h2>
        </div>
        <div>
          <span>METHOD / 03</span>
          <h2>Make the system prove that it deserves deployment.</h2>
        </div>
      </div>
      <div className="atlas-end">
        <p>THE MAP IS NOT THE TERRITORY. THE TESTS ARE.</p>
        <NextConcept index={1} setActive={setActive} />
      </div>
    </section>
  );
}

function FailureMuseum({ setActive }: { setActive: (index: number) => void }) {
  const exhibits = [
    {
      number: '001',
      failure: 'THE AI INVENTS A NUMBER.',
      response:
        'Critical calculations live in a deterministic core. The model can read; it cannot improvise the bill.',
      proof: 'JSON schema · adapters · confidence gate',
    },
    {
      number: '002',
      failure: 'THE MODEL WINS BY ACCIDENT.',
      response:
        'Every forecast faces a seasonal-naive baseline across 52 walk-forward origins before release.',
      proof: 'Quantile loss · CQR · immutable archive',
    },
    {
      number: '003',
      failure: 'DIRTY INPUT ENTERS QUIETLY.',
      response:
        'Untrusted files are isolated, sanitized and tested against malicious samples before touching the pipeline.',
      proof: '8 attack/clean fixtures · contract checks',
    },
    {
      number: '004',
      failure: 'THE BIGGEST MODEL DOES EVERYTHING.',
      response:
        'Work-shaped evals route each task to the cheapest model that clears the quality floor.',
      proof: 'Task families · cases · routing evidence',
    },
  ];

  return (
    <section className="museum">
      <header className="museum-strip">
        <span>ONE NIGHT ONLY</span>
        <span>BARCELONA · OPEN 24/7</span>
        <span>NO MAGIC INSIDE</span>
      </header>
      <div className="museum-hero">
        <p>EXHIBITION 03 / SYSTEMS THAT SURVIVED THEIR CREATOR</p>
        <h1>
          MUSEUM OF
          <br />
          <em>BEAUTIFUL</em>
          <br />
          FAILURES
        </h1>
        <div className="museum-ticket">
          <span>ADMIT ONE</span>
          <strong>AN–24</strong>
          <small>ASK HOW IT BREAKS</small>
        </div>
      </div>
      <div className="museum-thesis">
        <span>CURATOR&apos;S NOTE</span>
        <p>
          Most AI portfolios display what worked. Mine starts with what could go
          wrong — because a useful machine is defined by the failures it refuses
          to hide.
        </p>
      </div>
      <div className="exhibit-grid">
        {exhibits.map((exhibit) => (
          <article className="exhibit" key={exhibit.number}>
            <div className="exhibit-label">
              <span>EXHIBIT</span>
              <strong>{exhibit.number}</strong>
            </div>
            <h2>{exhibit.failure}</h2>
            <p>{exhibit.response}</p>
            <small>{exhibit.proof}</small>
          </article>
        ))}
      </div>
      <div className="museum-end">
        <h2>
          I DON&apos;T SELL
          <br />
          MAGIC.
        </h2>
        <p>I DESIGN ESCAPE ROUTES.</p>
        <NextConcept index={2} setActive={setActive} />
      </div>
    </section>
  );
}

function FieldFile({ setActive }: { setActive: (index: number) => void }) {
  return (
    <section className="field-file">
      <div className="file-noise" aria-hidden="true" />
      <header className="file-head">
        <span>EUROPEAN FIELD OFFICE</span>
        <strong>CASE FILE / AN–024</strong>
        <span>STATUS: ACTIVE</span>
      </header>
      <div className="file-title">
        <div className="identity-mark">
          A<span>/</span>N
        </div>
        <div>
          <p>SUBJECT: SYSTEM BUILDER IN TRANSITION</p>
          <h1>
            WANTED FOR
            <br />
            <em>USEFUL</em> PROBLEMS.
          </h1>
        </div>
        <div className="file-stamp">
          CLEARED
          <br />
          TO BUILD
        </div>
      </div>

      <div className="file-grid">
        <aside className="identity-card">
          <p className="file-label">IDENTIFICATION</p>
          <dl>
            <div>
              <dt>NAME</dt>
              <dd>Alessandro Noto</dd>
            </div>
            <div>
              <dt>BASE</dt>
              <dd>Barcelona, EU</dd>
            </div>
            <div>
              <dt>ORIGIN</dt>
              <dd>Marketing / SEO</dd>
            </div>
            <div>
              <dt>TRAJECTORY</dt>
              <dd>AI systems</dd>
            </div>
            <div>
              <dt>OPERATING MODE</dt>
              <dd>High agency</dd>
            </div>
          </dl>
          <blockquote>
            “Not obsessed with AI. Obsessed with removing work that should not
            exist.”
          </blockquote>
        </aside>

        <section className="operation-flow">
          <p className="file-label">STANDARD OPERATING PROCEDURE</p>
          <ol>
            <li>
              <span>01</span>
              <strong>OBSERVE</strong>
              <p>Find the real friction behind the requested feature.</p>
            </li>
            <li>
              <span>02</span>
              <strong>FORMALIZE</strong>
              <p>
                Turn tacit work into specs, contracts and decision boundaries.
              </p>
            </li>
            <li>
              <span>03</span>
              <strong>AUTOMATE</strong>
              <p>
                Use agents where language helps; deterministic code where truth
                matters.
              </p>
            </li>
            <li>
              <span>04</span>
              <strong>ATTACK</strong>
              <p>Test baselines, inputs, confidence and failure paths.</p>
            </li>
            <li>
              <span>05</span>
              <strong>SHIP</strong>
              <p>Leave a trace another human can inspect and operate.</p>
            </li>
          </ol>
        </section>

        <aside className="evidence-bag">
          <p className="file-label">SEALED EVIDENCE</p>
          <div>
            <span>EX–A</span>
            <strong>61</strong>
            <small>FORECAST TESTS</small>
          </div>
          <div>
            <span>EX–B</span>
            <strong>1,936</strong>
            <small>TEXT RECORDS</small>
          </div>
          <div>
            <span>EX–C</span>
            <strong>418</strong>
            <small>GRAPH ENTITIES</small>
          </div>
          <div>
            <span>EX–D</span>
            <strong>≥ .90</strong>
            <small>CONFIDENCE GATE</small>
          </div>
        </aside>
      </div>

      <div className="file-verdict">
        <span>FIELD ASSESSMENT / 2026</span>
        <p>
          Unusual because the subject can speak to the operator, model the
          workflow and still care enough to inspect the failure log.
        </p>
        <NextConcept index={3} setActive={setActive} />
      </div>
    </section>
  );
}

function HumanLoop({ setActive }: { setActive: (index: number) => void }) {
  return (
    <section className="human-loop">
      <div className="loop-scribble" aria-hidden="true">
        ∞
      </div>
      <header className="human-head">
        <span>A CONVERSATION ABOUT WORK</span>
        <span>HUMAN: ONLINE</span>
      </header>
      <div className="human-hero">
        <p className="speaker system-speaker">SYSTEM / 09:41</p>
        <h1>
          WHAT DO
          <br />
          YOU ACTUALLY
          <br />
          <i>DO?</i>
        </h1>
        <div className="answer">
          <p className="speaker">ALESSANDRO / NOW</p>
          <p>
            I find the point where messy human work becomes a system —
            <em> without deleting the human.</em>
          </p>
        </div>
      </div>

      <div className="dialogue">
        <article className="question">
          <span>SYSTEM / 09:42</span>
          <p>So you automate everything?</p>
        </article>
        <article className="reply">
          <span>ALESSANDRO / 09:42</span>
          <p>
            No. I automate repetition. Judgment keeps its name on the decision.
          </p>
        </article>
        <article className="question">
          <span>SYSTEM / 09:43</span>
          <p>How do I know you are not just good at talking about AI?</p>
        </article>
        <article className="reply evidence-reply">
          <span>ALESSANDRO / 09:43</span>
          <p>Make the claims executable.</p>
          <div className="proof-pills">
            <b>52× BACKTESTED</b>
            <b>61 TESTS</b>
            <b>1,936 RECORDS</b>
            <b>BASELINE GATED</b>
          </div>
        </article>
      </div>

      <div className="loop-method">
        <div>
          <span>HUMAN</span>
          <p>frames the consequence</p>
        </div>
        <i>→</i>
        <div>
          <span>SYSTEM</span>
          <p>repeats the work</p>
        </div>
        <i>→</i>
        <div>
          <span>EVIDENCE</span>
          <p>challenges the result</p>
        </div>
        <i>→</i>
        <div>
          <span>HUMAN</span>
          <p>owns the decision</p>
        </div>
      </div>

      <div className="human-end">
        <h2>
          THE MACHINE
          <br />
          IS NOT THE POINT.
        </h2>
        <p>The better decision is.</p>
        <NextConcept index={4} setActive={setActive} />
      </div>
    </section>
  );
}

export default function Home() {
  const [active, setActive] = useState(0);

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      const index = Number(event.key) - 1;
      if (index >= 0 && index < concepts.length) {
        setActive(index);
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
      if (event.key === 'ArrowRight') {
        setActive((current) => (current + 1) % concepts.length);
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
      if (event.key === 'ArrowLeft') {
        setActive(
          (current) => (current - 1 + concepts.length) % concepts.length,
        );
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  const switchConcept = (index: number) => {
    setActive(index);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <main className={'site-shell concept-' + concepts[active].mode}>
      <Switcher active={active} setActive={switchConcept} />
      <div key={active} className="concept-stage">
        {active === 0 && <Blackbox setActive={switchConcept} />}
        {active === 1 && <EvidenceAtlas setActive={switchConcept} />}
        {active === 2 && <FailureMuseum setActive={switchConcept} />}
        {active === 3 && <FieldFile setActive={switchConcept} />}
        {active === 4 && <HumanLoop setActive={switchConcept} />}
      </div>
      <aside className="keyboard-hint" aria-hidden="true">
        KEYS 1—5 / ← →
      </aside>
    </main>
  );
}
