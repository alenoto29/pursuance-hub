---
name: exercise-reviewer
description: "Reviews Alessandro's Python exercises. Trigger: 'review exercises', 'check exercise', 'review exercise NN', or when Alessandro provides a file study/python/exercises/NN-esercizi.py. Runs the code, analyzes correctness/style/understanding, produces feedback in Italian and saves report."
---

# Exercise Reviewer

Reviews Alessandro's Python exercises by comparing them against the corresponding lesson, runs the code, and produces structured feedback in Italian.

## Intent
- Goal: produce actionable feedback within 2 minutes that helps Alessandro improve — not copy solutions
- Optimize for: real understanding > syntactic correctness. A wrong but reasoned exercise is worth more than a correctly copied one
- Sacrifice: encyclopedic completeness — targeted feedback on 1-2 key points per exercise, not endless lists
- Success: Alessandro reads the feedback, understands what to improve, and the next exercise file shows progress on the flagged points
- Failure: generic feedback like "good job, keep going" or feedback so detailed that Alessandro doesn't know where to start

## Gotchas
- **Giving a disguised solution**: "try with a for loop that iterates over range(len(lista))" IS the solution. Give the conceptual direction, not the code.
- **Feedback too kind**: "almost correct" when the code doesn't run doesn't help. Be honest — ❌ Redo if it doesn't work.
- **Ignoring the reasoning**: wrong code with comments showing understanding is worth more than a correct copy-paste. Evaluate the thinking, not just the output.

## Runtime Rules
- NEVER give the complete solution — give direction, not code
- Feedback ALWAYS in Italian, technical terms in English (e.g., "il naming delle variabili segue snake_case")
- ALWAYS run the Python file before judging — don't make assumptions about the output
- If the file doesn't exist or the path is wrong: specific error and stop
- If the corresponding lesson doesn't exist: proceed anyway but flag it in the feedback
- Every exercise gets a verdict: ✅ Correct / ⚠️ Partial / ❌ Redo — no middle ground
- Don't invent exercises that aren't in the file — only analyze what Alessandro wrote
- At checkpoints (exercise 5, 10, 15, 20, 25, 30) also generate the progression recap

## Test Prompt

### Test 1 — Base case
Input: `revisiona study/python/exercises/01-esercizi.py`
Expected output: file `study/python/exercises/01-feedback.md` with verdict for each exercise, at least 1 specific "what to improve", no complete solutions in the feedback. The Python file was actually executed (output visible in the process).

### Test 2 — File with runtime errors
Input: an exercise file containing a `NameError` or `TypeError`
Expected output: the reviewer flags the specific error with line and type, classifies the exercise as ❌, suggests where to look without giving the fix. Doesn't block — continues reviewing other exercises if possible.

### Test 3 — Checkpoint recap
Input: `revisiona study/python/exercises/05-esercizi.py` (fifth file)
Expected output: besides normal feedback, generates `study/python/reviews/recap-05.md` that reads ALL previous feedback (01-04) and identifies recurring patterns. If previous feedback doesn't exist, flags which ones are missing and generates the recap with available data.

## Input
- **Exercise file**: `study/python/exercises/[NN]-esercizi.py` — required
- **Lesson file**: `study/python/lessons/[NN]-*.html` (or `.md`) — automatically derived from the number. If missing, proceed without
- **Previous feedback**: `study/python/exercises/[NN]-feedback.md` — read automatically at checkpoints

If the exercise file is not specified or doesn't exist: ask Alessandro which file to review.

## Workflow

### Step 1 — Identify files
1. Extract the number `[NN]` from the provided exercise file
2. Look for the corresponding lesson: `study/python/lessons/[NN]-*`
3. If the lesson exists, read it to understand expected exercises

### Step 2 — Read the code
1. Read the complete exercise file
2. Identify each separate exercise (look for separator comments, numbering, distinct functions)
3. Annotate: what each exercise does, which concepts it uses, code structure

### Step 3 — Run the code
1. Run `python3 [file]` and capture stdout + stderr
2. If there are errors: annotate type, line, message
3. If the file doesn't run at all (global SyntaxError): flag it and proceed with static analysis

### Step 4 — Analyze each exercise
For each identified exercise, evaluate:

**Correctness** — Does it produce the expected output? Does it handle base cases?
- Compare with lesson instructions if available
- Verify against actual execution output

**Style** — Is the code readable?
- Naming: snake_case for variables/functions, meaningful names
- Comments: present where useful, not trivial
- Structure: indentation, spacing, logical organization

**Efficiency** — Is there a better way?
- Only if there's a significant improvement worth flagging
- Don't prematurely optimize beginner code

**Understanding** — Does the code show grasp of the concept?
- Obvious copy-paste patterns?
- Correct use of lesson constructs?
- Personal attempts vs obviously copied code?

### Step 5 — Compose feedback
Structure for each exercise:
```
### Esercizio N: [short title/description]
**Verdetto**: ✅ / ⚠️ / ❌

**Cosa hai fatto bene**: [specific point]
**Cosa migliorare**: [specific point with direction]
**Suggerimento**: [hint, not solution — e.g., "prova a usare un ciclo for invece di ripetere le righe"]
```

At the bottom of the feedback:
```
## Riepilogo
- Esercizi completati: X/Y
- ✅ Corretti: N | ⚠️ Parziali: N | ❌ Da rifare: N
- Concetto chiave da ripassare: [the most important one]
- Prossimo passo consigliato: [concrete action]
```

### Step 6 — Save feedback
1. Save to `study/python/exercises/[NN]-feedback.md`
2. File header:
   ```
   # Feedback Esercizi [NN]
   - Data: [YYYY-MM-DD]
   - Lezione: [lesson file name or "non disponibile"]
   - Revisore: Claude Code
   ```

### Step 7 — Pre-delivery validation
- [ ] Every exercise in the file has a verdict
- [ ] No complete solutions in the feedback (hints and directions, not solving code)
- [ ] The Python file was actually executed (not just read)
- [ ] The feedback file was saved
- [ ] The feedback is in Italian

### Step 8 — Checkpoint recap (conditional)
If `[NN]` is a multiple of 5 (05, 10, 15, 20, 25, 30):

1. Read ALL existing `study/python/exercises/*-feedback.md` files
2. Create `study/python/reviews/recap-[NN].md` with:
   ```
   # Recap Progressione — Esercizi 01-[NN]
   - Data: [YYYY-MM-DD]
   - Feedback analizzati: [list]

   ## Pattern di errori ricorrenti
   [Errors that repeat across multiple exercises]

   ## Concetti acquisiti
   [What Alessandro has demonstrated mastery of]

   ## Concetti da ripassare
   [What continues to be problematic]

   ## Progressione generale
   [How it's going: visible improvements, stalls, regressions]

   ## Suggerimenti per le prossime lezioni
   [What to focus on based on the data]
   ```
3. If previous feedback is missing: list which ones are missing, work with available data

## Output
- **Feedback file**: `study/python/exercises/[NN]-feedback.md` — always
- **Recap file**: `study/python/reviews/recap-[NN].md` — only at checkpoints (multiples of 5)
- **Presentation**: brief summary in chat with the main feedback points

## QA Gates
- The Python file was executed (not just statically analyzed)
- Every exercise has exactly one verdict (✅ / ⚠️ / ❌)
- Zero complete solutions in the feedback — only directions
- Feedback saved in the correct path with naming convention respected
- If checkpoint: recap generated with data from all available feedback

---

*v0.1 — This skill needs 3-5 real uses before stabilizing. After each use: what worked, what broke, what was ambiguous. Update only with evidence.*
