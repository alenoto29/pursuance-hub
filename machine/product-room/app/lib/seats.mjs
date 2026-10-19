export const SEATS = [
  {
    "key": "product",
    "name": "Product Lead",
    "short": "Product",
    "initials": "PL",
    "pillar": "Product and scope",
    "question": "What outcome are we delivering and what is out of scope?",
    "dimension": "Product clarity",
    "color": "#e8a33d"
  },
  {
    "key": "ux",
    "name": "UX Researcher",
    "short": "UX",
    "initials": "UX",
    "pillar": "Experience and context",
    "question": "Do we understand the user journey and unresolved assumptions?",
    "dimension": "Experience clarity",
    "color": "#f06b3f"
  },
  {
    "key": "tech",
    "name": "Tech Lead",
    "short": "Tech Lead",
    "initials": "TL",
    "pillar": "Architecture and dependencies",
    "question": "What exists, what can be reused and which decisions remain?",
    "dimension": "Technical feasibility",
    "color": "#d94a6a"
  },
  {
    "key": "frontend",
    "name": "Frontend Engineer",
    "short": "Frontend",
    "initials": "FE",
    "pillar": "Interface production",
    "question": "Can the interface be implemented and verified across devices?",
    "dimension": "Frontend readiness",
    "color": "#9b5de5"
  },
  {
    "key": "backend",
    "name": "Backend Engineer",
    "short": "Backend",
    "initials": "BE",
    "pillar": "Data and execution",
    "question": "Are data, runtime boundaries and failure states explicit?",
    "dimension": "Backend readiness",
    "color": "#3d8bfd"
  },
  {
    "key": "qa",
    "name": "QA Engineer",
    "short": "QA",
    "initials": "QA",
    "pillar": "Evidence and acceptance",
    "question": "What evidence proves the outcome and what currently blocks it?",
    "dimension": "Verification readiness",
    "color": "#1fa67a"
  },
  {
    "key": "delivery",
    "name": "Delivery / Ops",
    "short": "Delivery",
    "initials": "DO",
    "pillar": "Sequence and operations",
    "question": "Who owns each task and can we start the first bounded step?",
    "dimension": "Delivery readiness",
    "color": "#4c6a92"
  }
];
export const byKey = Object.fromEntries(SEATS.map(s => [s.key, s]));
export const checkQuotes = () => [];

// ---------- card parsing ----------
const field = (text, label) => {
  // label at line start, or after a "·" or "|" when several fields share a line
  const m = text.match(new RegExp(`(?:^|[·|])[ \\t]*\\**${label}\\**[ \\t]*:[ \\t]*([^\\n·]+)`, "im"));
  return m ? m[1].replace(/\*+/g, "").trim() : "";
};
const num = (s) => { const m = (s || "").match(/(\d+(?:\.\d+)?)/); return m ? Number(m[1]) : null; };

export function parseOptionScores(text, optionIds) {
  // the option line itself uses "·" between options, so read to end of line
  const lm = text.match(/OPTION SCORES\**[ \t]*:[ \t]*([^\n]+)/i);
  const line = (lm ? lm[1] : "").split(/PILLAR SCORE|CONFIDENCE|FINAL SCORE/i)[0];
  const scores = {};
  for (const id of optionIds) {
    const m = line.match(new RegExp(`\\b${id}\\b\\]?\\s*[:=]?\\s*(\\d+(?:\\.\\d+)?)`));
    if (m) scores[id] = Math.max(0, Math.min(10, Number(m[1])));
  }
  return scores;
}

export function parseCard(text, optionIds) {
  const stance = field(text, "STANCE");
  const ruin = (field(text, "RUIN RISK").match(/none|possible|likely/i) || [""])[0].toLowerCase();
  const disagree = field(text, "I DISAGREE MOST WITH");
  const mentions = SEATS.flatMap(s => {
    const match = disagree.slice(0, 80).match(new RegExp(`\\b(?:${s.name}|${s.short}|${s.key})\\b`, "i"));
    return match ? [{ seat: s, index: match.index, length: match[0].length }] : [];
  }).sort((a, b) => a.index - b.index || b.length - a.length);
  const target = mentions[0]?.seat;
  const voteRaw = field(text, "VOTE");
  const vote = /dissent/i.test(voteRaw) ? "dissent" : /amend/i.test(voteRaw) ? "amend" : /endorse/i.test(voteRaw) ? "endorse" : "";
  return {
    stance,
    call: field(text, "THE CALL"),
    optionScores: parseOptionScores(text, optionIds),
    pillar: num(field(text, "PILLAR SCORE")) ?? num(field(text, "FINAL PILLAR SCORE")),
    finalScore: num(field(text, "FINAL SCORE")),
    confidence: num(field(text, "CONFIDENCE")),
    ruin,
    door: (field(text, "DOOR").match(/one-way|two-way/i) || [""])[0].toLowerCase(),
    disagreeWith: target ? target.key : null,
    disagreeLine: disagree,
    concede: field(text, "I CONCEDE"),
    moved: field(text, "MOVED"),
    vote,
    amendment: field(text, "AMENDMENT OR DISSENT"),
    oneLine: field(text, "ONE LINE FOR THE FOUNDER"),
    question: field(text, "QUESTION FOR THE FOUNDER"),
    risk: field(text, "THE RISK I SEE"),
    thisWeek: field(text, "WHAT I'D DO THIS WEEK"),
  };
}
