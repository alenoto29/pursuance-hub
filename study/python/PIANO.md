# Technical Foundations Plan — 7 Weeks

> 45 min/day | Start: March 24, 2026 | Rule: zero Claude for writing code

---

## Main Resources

| Resource | Type | When to use |
|----------|------|-------------|
| [Automate the Boring Stuff with Python](https://automatetheboringstuff.com) | Book (free) | Wk. 1-3 — primary Python resource |
| [Python Crash Course — Eric Matthes](https://nostarch.com/python-crash-course-3rd-edition) | Book | Wk. 1-3 — complement/alternative if a concept is unclear in ATBS |
| [Code — Charles Petzold](https://www.codehidden.com) | Book | Wk. 2+ — read 1 chapter every 2-3 days, parallel to the plan. How a computer works from scratch |
| [CS50 — Harvard](https://www.youtube.com/cs50) | Video course (free) | Weekends — 1 lecture per weekend, first 5 lectures |
| [Real Python](https://realpython.com/tutorials/projects/) | Tutorials + projects | When you want to deep-dive into a specific topic |
| [W3Resource — 9475 exercises](https://www.w3resource.com/python-exercises/) | Exercises | Every time you finish a chapter and want more practice |
| [Codewars](https://www.codewars.com) | Code challenges | Days when you don't feel like studying but want to do something |
| [Project Euler](https://projecteuler.net) | Algorithmic problems | From week 2 onward, 1-2 problems per week |
| [The Pragmatic Programmer — Hunt & Thomas](https://pragprog.com/titles/tpp20/) | Book | After week 3 — developer mindset and principles |
| [APIs for Beginners — freeCodeCamp](https://www.youtube.com/watch?v=GZvSYJDk-us) | Video course (free) | Wk. 4 — primary API resource |
| [SQL in 100 Seconds — Fireship](https://www.youtube.com/watch?v=zsjvFFKOm3c) | Video | Wk. 5 day 1 — conceptual intro |
| [SQLBolt](https://sqlbolt.com) | Interactive course | Wk. 5 — SQL fundamentals, guided exercises |
| [Select Star SQL](https://selectstarsql.com) | Interactive book (free) | Wk. 5 — complement to SQLBolt, narrative approach with real dataset |
| [W3Resource — SQL Exercises](https://www.w3resource.com/sql-exercises/) | Exercises | Wk. 5-6 — extra practice after each SQL topic |
| [SQLZoo](https://sqlzoo.net) | Interactive tutorial | Wk. 5-6 — alternative exercises when you want variety |
| [cs.fyi — How the Internet Works](https://cs.fyi/guide/how-does-internet-work) | Guide | Wk. 7 — how the web works |
| [Learn Git Branching](https://learngitbranching.js.org) | Interactive | Wk. 7 — real Git |
| [Teach Yourself CS](https://teachyourselfcs.com) | Curated guide | Ongoing reference — roadmap to understand what you know and what you don't |
| [roadmap.sh/computer-science](https://roadmap.sh/computer-science) | Visual map | Ongoing reference — general orientation |

### YouTube (daily, while eating or on break)

| Channel | Focus | Link |
|---------|-------|------|
| Fireship | Tech concepts in 100 seconds | [youtube.com/@Fireship](https://www.youtube.com/@Fireship) |
| 3Blue1Brown | Math and CS visualized | [youtube.com/@3blue1brown](https://www.youtube.com/@3blue1brown) |
| Computerphile | CS deep dives | [youtube.com/@Computerphile](https://www.youtube.com/@Computerphile) |
| Tech With Tim | Progressive Python tutorials | [youtube.com/@TechWithTim](https://www.youtube.com/@TechWithTim) |
| NetworkChuck | Networking and infrastructure | [youtube.com/@NetworkChuck](https://www.youtube.com/@NetworkChuck) |

---

## Week 1-3: Python

### Week 1

**Active resources**: ATBS Ch.1-4 | CS50 Lecture 0 (weekend) | Codewars (optional, 8kyu kata)

| Day | Date | Topic | Resources | Exercise |
|-----|------|-------|-----------|----------|
| 1 | Mon 24/3 | Setup + Ch.1: Python Basics | ATBS Ch.1 | Program that asks your name and greets you |
| 2 | Tue 25/3 | Flow Control (if/else, while, for) | ATBS Ch.2 + [W3R: Flow Control](https://www.w3resource.com/python-exercises/python-conditional-statements-and-loop-exercises.php) | Program that tells if a number is even or odd |
| 3 | Wed 26/3 | Flow Control continued | ATBS Ch.2 exercises + 1 Codewars 8kyu kata | "Guess the number" game (random) |
| 4 | Thu 27/3 | Functions (parameters, return) | ATBS Ch.3 + [W3R: Functions](https://www.w3resource.com/python-exercises/python-functions-exercises.php) | Function that filters keywords with volume > 100 |
| 5 | Fri 28/3 | Scope, local/global variables | ATBS Ch.3 continued | Rewrite the day 3 game using functions |
| 6 | Sat 29/3 | Lists (indices, slicing, methods) | ATBS Ch.4 + [W3R: Lists](https://www.w3resource.com/python-exercises/list/) | Interactive grocery list (add, remove, display) |
| 7 | Sun 30/3 | **Review + CS50** | CS50 Lecture 0 (Scratch) + reread repo scripts | Read `03_keyword_merger.py`, comment line by line |

**Start Petzold's "Code"**: read the first 2 chapters this week, at your own pace.

### Week 2

**Active resources**: ATBS Ch.5-6,9 | CS50 Lecture 1 (weekend) | Petzold Ch.3-5 | Project Euler (start)

| Day | Date | Topic | Resources | Exercise |
|-----|------|-------|-----------|----------|
| 8 | Mon 31/3 | Dictionaries (key-value, methods) | ATBS Ch.5 + [W3R: Dictionaries](https://www.w3resource.com/python-exercises/dictionary/) | Dictionary keyword → search volume |
| 9 | Tue 1/4 | Nested dictionaries | ATBS Ch.5 + Python Crash Course Ch.6 as reference | Data structure with 3 energy offers (name, price, provider) |
| 10 | Wed 2/4 | Strings (f-strings, methods) | ATBS Ch.6 + [W3R: Strings](https://www.w3resource.com/python-exercises/string/) | Function that checks if title tag > 60 chars |
| 11 | Thu 3/4 | File I/O | ATBS Ch.9 + [Real Python: File I/O](https://realpython.com/read-write-files-python/) | Read .txt file with keywords, count them, save result |
| 12 | Fri 4/4 | CSV with Python (csv module) | ATBS Ch.16 (CSV) + [Real Python: CSV](https://realpython.com/python-csv/) | Filter Ahrefs keywords with volume > 50, save new CSV |
| 13 | Sat 5/4 | JSON with Python (json module) | [Real Python: JSON](https://realpython.com/python-json/) + Project Euler problem #1 | Read/modify/resave jsonld_schema_20260312.json |
| 14 | Sun 6/4 | **PROJECT + CS50** | CS50 Lecture 1 (C/Python intro) | Script from scratch: read CSV → filter by volume → sort → save → summary |

**Petzold**: Ch.3-5 during the week. It will explain binary code, boolean logic, circuits — the foundation of everything.

### Week 3

**Active resources**: ATBS Ch.7-8,10 | CS50 Lecture 2 (weekend) | Petzold Ch.6-8 | Pragmatic Programmer (start)

| Day | Date | Topic | Resources | Exercise |
|-----|------|-------|-----------|----------|
| 15 | Mon 7/4 | Regex | ATBS Ch.7 + [W3R: Regex](https://www.w3resource.com/python-exercises/re/) | Basic pattern matching |
| 16 | Tue 8/4 | Advanced Regex | ATBS Ch.7 + [Real Python: Regex](https://realpython.com/regex-python/) | Extract URLs and titles from text |
| 17 | Wed 9/4 | Web scraping (requests + BeautifulSoup) | ATBS Ch.12 + [Real Python: Web Scraping](https://realpython.com/beautiful-soup-web-scraper-python/) | Install and make first request |
| 18 | Thu 10/4 | Practical web scraping | [Real Python: Practical Web Scraping](https://realpython.com/python-web-scraping-practical-introduction/) | Scraper that gets the title tag from a URL |
| 19 | Fri 11/4 | **Reread repo scripts** | Pragmatic Programmer Ch.1-2 | Comment `01_arera_extractor.py` and `02_competitor_scraper.py` |
| 20-21 | Sat-Sun 12-13/4 | **FINAL PYTHON PROJECT + CS50** | CS50 Lecture 2 (Arrays) + Project Euler #2-3 | Script from scratch: URL → download page → extract title, meta, H1, count H2 → mini report |

**Petzold**: Ch.6-8. You enter the part on logic gates and how computers calculate. After these chapters, "the computer executes instructions" will no longer be an empty phrase.

---

## Week 4: API + HTTP

**Active resources**: freeCodeCamp API video | CS50 Lecture 3 (weekend) | Petzold Ch.9-11 | Pragmatic Programmer Ch.3-4

| Day | Date | Topic | Resources | Exercise |
|-----|------|-------|-----------|----------|
| 22 | Mon 14/4 | HTTP Theory (GET, POST, status code, JSON, header) | [APIs for Beginners](https://www.youtube.com/watch?v=GZvSYJDk-us) first 45 min + [MDN: HTTP Overview](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview) | Notes on: how a request works |
| 23 | Tue 15/4 | First API call | [Real Python: API Integration](https://realpython.com/api-integration-in-python/) | Python script: Barcelona weather via OpenWeatherMap |
| 24 | Wed 16/4 | Authentication (API key vs OAuth) | [Real Python: API Authentication](https://realpython.com/python-api/) | Call NewsAPI with your API key |
| 25 | Thu 17/4 | POST request | freeCodeCamp video continued | Use JSONPlaceholder to create a post via API |
| 26 | Fri 18/4 | GSC API | [Google Search Console API docs](https://developers.google.com/webmaster-tools/v1/api_reference_index) | Script that downloads top 10 queries |
| 27-28 | Sat-Sun 19-20/4 | **PROJECT + CS50** | CS50 Lecture 3 (Algorithms) + Project Euler #4-5 | Script: call 2 APIs → combine results → save JSON report |

---

## Week 5: SQL Fundamentals

**Active resources**: SQLBolt | Select Star SQL | CS50 Lecture 4 (weekend) | Petzold Ch.12-14 | Pragmatic Programmer Ch.5-6

> This week is pure SQL — no Python. The goal is to think in terms of tables, relationships, and queries before touching sqlite3.

| Day | Date | Topic | Resources | Exercise |
|-----|------|-------|-----------|----------|
| 29 | Mon 21/4 | What is a relational database (tables, rows, columns, PK, FK) | [SQL in 100 Seconds](https://www.youtube.com/watch?v=zsjvFFKOm3c) + [Computerphile: SQL](https://www.youtube.com/watch?v=Ls_LzOZ7x0c) + SQLBolt Intro | Watch the videos, complete SQLBolt intro. Notes: "what is a table, what is a query, what is a primary key" |
| 30 | Tue 22/4 | SELECT, WHERE, ORDER BY, LIMIT | [SQLBolt](https://sqlbolt.com) Lessons 1-4 | Complete all SQLBolt exercises 1-4 |
| 31 | Wed 23/4 | Filtering: DISTINCT, LIKE, BETWEEN, IN, AND/OR | [SQLBolt](https://sqlbolt.com) Lessons 5-6 + [W3R: SQL WHERE](https://www.w3resource.com/sql-exercises/sql-boolean-operators.php) | Write 5 different queries on the same table using different operators |
| 32 | Thu 24/4 | Aggregates: COUNT, SUM, AVG, MIN, MAX, GROUP BY, HAVING | [SQLBolt](https://sqlbolt.com) Lessons 7-8 + [Select Star SQL](https://selectstarsql.com) Ch.1 | Exercises: count, sum, group. "How many keywords have volume > 1000?" thinking in SQL |
| 33 | Fri 25/4 | JOINs: INNER JOIN, LEFT JOIN, concept of relationships between tables | [SQLBolt](https://sqlbolt.com) Lessons 9-12 + [Select Star SQL](https://selectstarsql.com) Ch.2 | JOIN exercises: join 2 tables, understand the difference between INNER and LEFT |
| 34-35 | Sat-Sun 26-27/4 | **PROJECT + CS50** | CS50 Lecture 4 (Memory) + Project Euler #6-7 | **Design on paper**: draw the schema of an SEO DB with 3 tables (keywords, pages, rankings). For each table: columns, types, PK, FK. Then write 10 SQL queries on SQLBolt/SQLZoo that answer real questions ("top 10 keywords by volume", "pages with more than 3 keywords", "average volume by difficulty range") |

**Petzold**: Ch.12-14. Now you understand how memory works — and a database is exactly that: structured data in persistent memory.

---

## Week 6: SQL + Python

**Active resources**: Real Python SQLite | W3R SQL Exercises | SQLZoo | CS50 Lecture 5 (weekend) | Petzold Ch.15+ | Pragmatic Programmer Ch.7-8

> Now you connect SQL to Python. Everything you did manually on SQLBolt, you do from code with sqlite3.

| Day | Date | Topic | Resources | Exercise |
|-----|------|-------|-----------|----------|
| 36 | Mon 28/4 | Subqueries + CREATE TABLE, INSERT, UPDATE, DELETE | [SQLBolt](https://sqlbolt.com) Lessons 13-18 + [W3R: SQL Subqueries](https://www.w3resource.com/sql-exercises/subqueries/index.php) | Complete SQLBolt 13-18. Write a subquery: "keywords with volume above average" |
| 37 | Tue 29/4 | Data modeling: normalization (1NF, 2NF), primary keys and foreign keys | [Computerphile: Normalization](https://www.youtube.com/watch?v=GFQaEYEc8_8) + notes | Take the paper schema from wk.5: normalize it. Remove duplications, add FK where needed. Rewrite the clean schema |
| 38 | Wed 30/4 | SQLite with Python: connect, cursor, execute, fetchall | [Real Python: SQLite](https://realpython.com/python-sql-libraries/) | Create DB `seo.db` with table `keywords` (keyword TEXT, volume INT, difficulty INT, url TEXT). Insert 5 rows from Python |
| 39 | Thu 1/5 | CSV → SQLite pipeline | [Real Python: CSV](https://realpython.com/python-csv/) (review) + sqlite3 docs | Script: read Ahrefs CSV → insert all rows into SQLite → query from Python: top 10 by volume with difficulty < 30 |
| 40 | Fri 2/5 | Query from Python + formatted output | Real Python SQLite continued | Script: read from DB → filter → sort → print formatted report to terminal with f-strings. Add command line parameters (argparse or input) |
| 41-42 | Sat-Sun 3-4/5 | **PROJECT + CS50** | CS50 Lecture 5 (Data Structures) + Project Euler #8-10 | **Complete mini SEO DB**: create 3 tables (keywords, pages, rankings) with FK → import data from CSV → write 5 Python queries that answer business questions: "keywords that lost positions", "pages with most keywords in top 10", "average difficulty per page", "keywords without ranking", "volume vs position comparison" |

**Petzold**: final chapters. You've completed the journey from binary code to operating systems.

---

## Week 7: Web + Git + Integration

**Active resources**: cs.fyi | Learn Git Branching | Pragmatic Programmer final chapters

> Closing week: understand how the web works underneath, learn real Git, and build a final project that uses everything — Python, SQL, API, Flask.

| Day | Date | Topic | Resources | Exercise |
|-----|------|-------|-----------|----------|
| 43 | Mon 5/5 | How the web works (DNS, HTTP, client-server) | [cs.fyi](https://cs.fyi/guide/how-does-internet-work) + [Fireship: DNS in 100 Seconds](https://www.youtube.com/watch?v=UVR9lhUGAyU) | Notes: from browser to server and back |
| 44 | Tue 6/5 | How WordPress works underneath (PHP, MySQL) | [Fireship: PHP in 100 Seconds](https://www.youtube.com/watch?v=a7_WFUlFS94) + independent research | Notes: what happens when you load a WordPress page. Note the connection: WordPress uses MySQL — the same SQL you learned |
| 45 | Wed 7/5 | Real Git (branch, merge, rebase) | [Learn Git Branching](https://learngitbranching.js.org) | Complete "Main" levels |
| 46 | Thu 8/5 | Practical Git | [Atlassian Git Tutorials](https://www.atlassian.com/git/tutorials) | Test repo: branch, merge, conflict, resolve |
| 47 | Fri 9/5 | What an MCP server is under the hood | [MCP Spec](https://spec.modelcontextprotocol.io) + notes with new knowledge | Write a document: "how an MCP server works" in your own words |
| 48-49 | Sat-Sun 10-11/5 | **FINAL PROJECT** | Project Euler #8-10 | From scratch: CSV → SQLite (3 tables with JOIN) → local API with Flask → `GET /keywords?min_volume=100&max_difficulty=30` → JSON response. Bonus: add `POST /keywords` to insert new keywords via API |

---

## After the 7 weeks: papers and advanced reading

Read at your own pace, 1 paper every 1-2 weeks. You don't need to understand every formula — you need to understand the IDEA.

| Paper | Year | Why read it | Link |
|-------|------|-------------|------|
| Attention Is All You Need | 2017 | Foundation of Transformers (GPT, Claude). The engine of modern AI | [arxiv.org/abs/1706.03762](https://arxiv.org/abs/1706.03762) |
| ReAct: Synergizing Reasoning and Acting in LLMs | 2023 | The pattern behind AI agents. Claude Code works this way | [arxiv.org/abs/2210.03629](https://arxiv.org/abs/2210.03629) |
| Retrieval-Augmented Generation (RAG) | 2020 | How to give an LLM access to external data. Core of your future agency | [arxiv.org/abs/2005.11401](https://arxiv.org/abs/2005.11401) |
| Toolformer: LLMs Can Teach Themselves to Use Tools | 2023 | Why what you do with Claude Code works | [arxiv.org/abs/2302.04761](https://arxiv.org/abs/2302.04761) |
| On the Criteria for Decomposing Systems into Modules | 1972 | How to divide systems into pieces. Applicable to skills, workflows, agents | [win.tue.nl/~wstomv/edu/2ip30/references/criteria_for_modularization.pdf](https://www.win.tue.nl/~wstomv/edu/2ip30/references/criteria_for_modularization.pdf) |
| MapReduce: Simplified Data Processing on Large Clusters | 2004 | How Google processes data at scale. Mindset for thinking big | [research.google/pubs/pub62/](https://research.google/pubs/pub62/) |

**Advanced book**: [Designing Data-Intensive Applications — Martin Kleppmann](https://dataintensive.net) → after the papers, when you want to understand how real systems are built at scale.

---

## Rules

1. **45 min/day** of active study, no more. Consistency > intensity
2. **DO NOT use Claude to write code.** Only for explanations
3. When you get stuck: Google first, then Claude to understand. Never to copy
4. If you skip a day, pick up from the exact point. Don't restart
5. Every Sunday: review what you did, note what you didn't understand
6. **Petzold + CS50 + YouTube**: they run in parallel, not as substitutes. They serve as cultural "background"
7. **Project Euler + Codewars**: use them as warm-up or in idle moments. 1-2 problems per week is enough

---

## Tracking

Mark with ✅ when you complete a day:

```
Wk.1: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Wk.2: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Wk.3: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Wk.4: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Wk.5: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Wk.6: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Wk.7: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
```

CS50 Lectures:
```
[ ] Lecture 0 (Scratch)
[ ] Lecture 1 (C/Python)
[ ] Lecture 2 (Arrays)
[ ] Lecture 3 (Algorithms)
[ ] Lecture 4 (Memory)
[ ] Lecture 5 (Data Structures)
```

Petzold "Code":
```
[ ] Ch. 1-2   [ ] Ch. 3-5   [ ] Ch. 6-8
[ ] Ch. 9-11  [ ] Ch. 12-14 [ ] Ch. 15+
```

Pragmatic Programmer:
```
[ ] Ch. 1-2  [ ] Ch. 3-4  [ ] Ch. 5-6  [ ] Ch. 7-8
```

---

*Created: March 23, 2026 | Updated: March 31, 2026 — integrated SQL as second pillar*
