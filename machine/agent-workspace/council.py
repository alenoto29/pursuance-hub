"""Persistent council state machine. Runtime dispatch belongs to the existing queue.

All functions use the caller's transaction. pump's enqueue callback returns a durable
run ID; only validated, signed structured output can cross a round barrier.
"""
import json
import math
import store

ROLES = store.WORKERS[:-1]
ACTIVE = ('queued', 'running', 'cancel_requested')


class Error(ValueError):
    def __init__(self, code, message, status=400):
        super().__init__(message)
        self.code, self.message, self.status = code, message, status


def fail(message, code='invalid_input', status=400):
    raise Error(code, message, status)


def text(value, name, limit=8000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        fail('Invalid ' + name)
    return value.strip()


def brief_data(raw):
    if not isinstance(raw, dict):
        fail('Brief must be an object')
    b = dict(raw)
    for field in ('objective', 'scope', 'weight_reason'):
        b[field] = text(b.get(field), field)
    options = b.get('options')
    if not isinstance(options, list) or not 1 <= len(options) <= 6:
        fail('One to six explicit options required')
    b['options'] = [{'id': text(o.get('id'), 'option ID', 40), 'label': text(o.get('label'), 'option label', 100)} for o in options if isinstance(o, dict)]
    if len(b['options']) != len(options) or len({o['id'] for o in b['options']}) != len(options):
        fail('Distinct option IDs required')
    b['weights'] = b.get('weights', {r: 1 for r in ROLES})
    if not isinstance(b['weights'], dict) or set(b['weights']) != set(ROLES) or any(type(v) is not int or not 1 <= v <= 3 for v in b['weights'].values()):
        fail('Seven role weights must be integers 1–3')
    b['sources'] = b.get('sources', [])
    if not isinstance(b['sources'], list) or len(b['sources']) > 30:
        fail('Invalid sources')
    b['sources'] = [text(s, 'source') for s in b['sources']]
    b['secretary'] = b.get('secretary', False)
    if type(b['secretary']) is not bool:
        fail('Invalid secretary flag')
    b['max_runs'] = b.get('max_runs', 21)
    if type(b['max_runs']) is not int or not 21 <= b['max_runs'] <= 63:
        fail('Budget must be 21–63 calls, finite')
    return b


def row(db, cid):
    r = db.execute('SELECT * FROM council WHERE id=?', (cid,)).fetchone()
    if not r:
        fail('Council not found', 'not_found', 404)
    return dict(r)


def revision(db, c):
    r = dict(db.execute('SELECT * FROM council_revision WHERE id=?', (c['revision_id'],)).fetchone())
    r['brief'] = json.loads(r['brief'])
    return r


def cards(db, cid):
    return [dict(r) for r in db.execute('SELECT * FROM council_card WHERE council_id=? ORDER BY created_at,id', (cid,))]


def current_cards(db, cid):
    return [c for c in cards(db, cid) if c['state'] != 'stale']


def add_card(db, c, role, rnd, supersedes=None):
    ident = store.uid()
    db.execute('INSERT INTO council_card(id,council_id,revision_id,role,round,state,supersedes,created_at) VALUES (?,?,?,?,?,?,?,?)',
               (ident, c['id'], c['revision_id'], role, rnd, 'pending', supersedes, store.now()))
    return ident


def create(db, payload):
    rid = text(payload.get('request_id'), 'request ID', 120)
    existing = db.execute('SELECT id,payload FROM council WHERE request_id=?', (rid,)).fetchone()
    canonical = store.encoded(payload)
    if existing:
        if existing['payload'] != canonical:
            fail('Request ID reused for different council', 'request_conflict', 409)
        return get(db, existing['id'])
    b = brief_data(payload.get('brief'))
    source = payload.get('conversation_id', 'product-room')
    conv = db.execute('SELECT kind FROM conversation WHERE id=?', (source,)).fetchone()
    if not conv or conv['kind'] != 'group':
        fail('Council requires an existing shared group')
    ident, rev = store.uid(), store.uid()
    cid = 'council-' + ident
    db.execute('INSERT INTO conversation VALUES (?,?,?,?)', (cid, 'Consiglio · ' + b['objective'][:70], 'group', 'product'))
    for role in ROLES + (('secretary',) if b['secretary'] else ()):
        db.execute('INSERT INTO membership VALUES (?,?)', (cid, role))
    for grant in db.execute('SELECT project_id FROM context_grant WHERE conversation_id=? AND active=1', (source,)).fetchall():
        db.execute('INSERT INTO context_grant(project_id,conversation_id,active) VALUES (?,?,1)', (grant[0], cid))
    db.execute('INSERT INTO council(id,request_id,payload,conversation_id,source_conversation_id,revision_id,state,max_runs,source_context,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)',
               (ident, rid, canonical, cid, source, rev, 'running', b['max_runs'], store.encoded(store.project_context(db, source)), store.now()))
    db.execute('INSERT INTO council_revision VALUES (?,?,?,?,?,?,?,?)', (rev, ident, 1, store.encoded(b), 'Initial brief', '{}', store.encoded(list(ROLES)), store.now()))
    c = row(db, ident)
    for role in ROLES:
        add_card(db, c, role, 1)
    return get(db, ident)


def artifact(db, c, kind, body):
    raw = store.encoded(body)
    db.execute('INSERT INTO council_artifact(council_id,revision_id,kind,body,created_at) VALUES (?,?,?,?,?)', (c['id'], c['revision_id'], kind, raw, store.now()))
    db.execute('UPDATE council SET ' + kind + '=? WHERE id=?', (raw, c['id']))


def invalidate_outputs(db, cid):
    db.execute("UPDATE council_artifact SET state='stale' WHERE council_id=? AND state='valid'", (cid,))
    db.execute('UPDATE council SET cruxes=NULL,candidate=NULL,report=NULL,handoff=NULL,completion_marker=NULL WHERE id=?', (cid,))


def cancel_active(db, cid):
    linked = db.execute("SELECT r.* FROM run r JOIN council_card c ON c.run_id=r.id WHERE c.council_id=? AND r.state IN ('queued','running','cancel_requested')", (cid,)).fetchall()
    uncertain = False
    for r in linked:
        state = 'cancelled' if r['state'] == 'queued' else 'cancel_requested'
        uncertain |= state == 'cancel_requested'
        db.execute('UPDATE run SET state=?,cancel_requested=1 WHERE id=?', (state, r['id']))
    return uncertain


def sync_context(db, cid):
    c = row(db, cid)
    if store.archived_council(db, cid):
        return c
    if store.encoded(store.project_context(db, c['source_conversation_id'])) != c['source_context']:
        cancel_active(db, cid)
        invalidate_outputs(db, cid)
        db.execute("UPDATE council_card SET state='stale',invalidation_reason='Shared project context changed' WHERE council_id=? AND state!='stale'", (cid,))
        db.execute("UPDATE council SET state='context_changed' WHERE id=?", (cid,))
    return row(db, cid)


def get(db, cid):
    c = sync_context(db, cid)
    all_cards = cards(db, cid)
    for card in all_cards:
        card['body'] = json.loads(card['body']) if card['body'] else None
    qs = [dict(q) for q in db.execute('SELECT * FROM council_question WHERE council_id=? ORDER BY rowid', (cid,))]
    revs = [dict(r) for r in db.execute('SELECT * FROM council_revision WHERE council_id=? ORDER BY number', (cid,))]
    for rev in revs:
        for key in ('brief', 'diff', 'impacted_roles'):
            rev[key] = json.loads(rev[key])
    for key in ('cruxes', 'candidate', 'report', 'handoff', 'completion_marker'):
        c[key] = json.loads(c[key]) if c[key] else None
    c['archived_unknown'] = store.archived_council(db, cid)
    if c['archived_unknown']:
        c['stored_state'], c['state'] = c['state'], 'archived_unknown'
    c.pop('payload')
    c.pop('source_context')
    c.update(brief=revision(db, c)['brief'], cards=all_cards, questions=qs, revisions=revs,
             expected=21, completed=sum(x['state'] == 'valid' for x in all_cards),
             failed=sum(x['state'] in ('failed', 'invalid') for x in all_cards), stale=sum(x['state'] == 'stale' for x in all_cards),
             cost_eur=None, quota_remaining=None, roles=list(ROLES), execution='sequential role simulation; same Codex adapter')
    return c


def list_councils(db):
    return [get(db, r[0]) for r in db.execute('SELECT id FROM council ORDER BY created_at DESC').fetchall()]


def mutation(db, cid, kind, payload):
    rid = text(payload.get('request_id'), 'request ID', 120)
    canonical = store.encoded(payload)
    old = db.execute('SELECT * FROM council_mutation WHERE request_id=?', (rid,)).fetchone()
    if old:
        if old['council_id'] != cid or old['kind'] != kind or old['payload'] != canonical:
            fail('Mutation request ID conflict', 'request_conflict', 409)
        return True
    db.execute('INSERT INTO council_mutation VALUES (?,?,?,?)', (rid, cid, canonical, kind))
    return False


def answer(db, cid, payload):
    if store.archived_council(db, cid):
        fail('Archived unknown council cannot resume', 'archived_unknown', 409)
    c = sync_context(db, cid)
    if mutation(db, cid, 'answer', payload):
        return get(db, cid)
    q = db.execute('SELECT * FROM council_question WHERE id=? AND council_id=?', (payload.get('question_id'), cid)).fetchone()
    if not q:
        fail('Question not found', 'not_found', 404)
    if payload.get('revision_id') != c['revision_id'] or q['revision_id'] != c['revision_id'] or q['state'] != 'pending':
        fail('Question revision changed or already answered; review current revision', 'revision_conflict', 409)
    if c['state'] != 'waiting_for_input':
        fail('Council cannot resume in this state', 'revision_conflict', 409)
    db.execute("UPDATE council_question SET state='answered',answer=? WHERE id=?", (text(payload.get('answer'), 'answer'), q['id']))
    old = db.execute('SELECT * FROM council_card WHERE id=?', (q['card_id'],)).fetchone()
    db.execute("UPDATE council_card SET state='stale',invalidation_reason='Owner answered question' WHERE id=?", (old['id'],))
    add_card(db, c, old['role'], old['round'], old['id'])
    if not db.execute("SELECT 1 FROM council_question WHERE council_id=? AND revision_id=? AND state='pending'", (cid, c['revision_id'])).fetchone():
        db.execute("UPDATE council SET state='running' WHERE id=?", (cid,))
    return get(db, cid)


def revise(db, cid, payload):
    if store.archived_council(db, cid):
        fail('Archived unknown council cannot resume', 'archived_unknown', 409)
    c = row(db, cid)
    if mutation(db, cid, 'revise', payload):
        return get(db, cid)
    if store.remote_outcome_unknown(db, cid):
        fail('Remote outcome remains unknown; revision cannot reconcile it', 'needs_reconciliation', 409)
    old = revision(db, c)
    if payload.get('expected_revision') not in (c['revision_id'], old['number']):
        fail('Stale council revision', 'revision_conflict', 409)
    b = brief_data(payload.get('brief'))
    impacted = payload.get('impacted_roles')
    if not isinstance(impacted, list) or not impacted or len(set(impacted)) != len(impacted) or any(r not in ROLES for r in impacted):
        fail('Explicit nonempty impacted_roles required; use all roles if uncertain')
    reason = text(payload.get('reason'), 'invalidation reason')
    if b['options'] != old['brief']['options'] or b['weights'] != old['brief']['weights']:
        if set(impacted) != set(ROLES):
            fail('Options or weights changes require all roles to review')
    uncertain = cancel_active(db, cid)
    invalidate_outputs(db, cid)
    newrev = store.uid()
    diff = {k: {'before': old['brief'].get(k), 'after': b[k]} for k in b if b[k] != old['brief'].get(k)}
    db.execute('INSERT INTO council_revision VALUES (?,?,?,?,?,?,?,?)', (newrev, cid, old['number'] + 1, store.encoded(b), reason, store.encoded(diff), store.encoded(impacted), store.now()))
    db.execute("UPDATE council SET revision_id=?,round=1,state=?,max_runs=?,source_context=? WHERE id=?", (newrev, 'stop_requested' if uncertain else 'running', b['max_runs'], store.encoded(store.project_context(db, c['source_conversation_id'])), cid))
    if b['secretary']:
        db.execute('INSERT OR IGNORE INTO membership VALUES (?,?)',(c['conversation_id'],'secretary'))
    else:
        db.execute("DELETE FROM membership WHERE conversation_id=? AND worker_id='secretary'",(c['conversation_id'],))
    # Later-round cards depend on the shared earlier round; retain unaffected discovery.
    for card in current_cards(db, cid):
        if card['role'] in impacted or card['round'] > 1 or card['state'] != 'valid':
            db.execute("UPDATE council_card SET state='stale',invalidation_reason=? WHERE id=?", (reason, card['id']))
    db.execute("UPDATE council_question SET state='obsolete' WHERE council_id=? AND state='pending'", (cid,))
    # Refresh explicit project grants; no history from the source group is imported.
    db.execute('UPDATE context_grant SET active=0 WHERE conversation_id=?', (c['conversation_id'],))
    for g in db.execute('SELECT project_id FROM context_grant WHERE conversation_id=? AND active=1', (c['source_conversation_id'],)).fetchall():
        db.execute('INSERT INTO context_grant(project_id,conversation_id,active) VALUES (?,?,1)', (g[0], c['conversation_id']))
    c = row(db, cid)
    valid_roles = {x['role'] for x in current_cards(db, cid) if x['round'] == 1}
    for role in ROLES:
        if role not in valid_roles:
            add_card(db, c, role, 1)
    return get(db, cid)


def stop(db, cid, payload=None):
    if store.archived_council(db, cid):
        return get(db, cid)
    c = row(db, cid)
    uncertain = cancel_active(db, cid)
    invalidate_outputs(db, cid)
    db.execute('UPDATE council SET state=?,stop_state=? WHERE id=?', ('stop_requested' if uncertain else 'stopped', 'remote_unverified' if uncertain else 'confirmed_before_dispatch', cid))
    return get(db, cid)


def number(value, maximum, label):
    if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= maximum:
        fail('Invalid ' + label)


def strings(value, label):
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        fail('Invalid ' + label)


def validate_dag(tasks):
    if not isinstance(tasks, list) or not tasks:
        fail('Candidate needs bounded tasks')
    byid = {}
    for t in tasks:
        if not isinstance(t, dict):
            fail('Invalid task')
        ident = text(t.get('id'), 'task ID', 100)
        if ident in byid or t.get('owner') not in ROLES:
            fail('Duplicate task or invalid owner')
        text(t.get('title'), 'task title', 500)
        strings(t.get('acceptance'), 'task acceptance')
        strings(t.get('depends_on'), 'task dependencies')
        if not t['acceptance']:
            fail('Nonempty acceptance required')
        byid[ident] = t
    visiting, done = set(), set()
    def visit(ident):
        if ident not in byid or ident in visiting:
            fail('Missing or cyclic dependency')
        if ident in done:
            return
        visiting.add(ident)
        for dep in byid[ident]['depends_on']:
            visit(dep)
        visiting.remove(ident)
        done.add(ident)
    for ident in byid:
        visit(ident)
    return tasks


def validate_card(body, card, c, b):
    if not isinstance(body, dict) or body.get('role') != card['role'] or body.get('round') != card['round'] or body.get('revision_id') != card['revision_id']:
        fail('Wrong card signature: role, round and revision must match')
    text(body.get('summary'), 'summary', 6000)
    for key in ('facts', 'assumptions', 'unknowns', 'blockers'):
        strings(body.get(key), key)
    question = body.get('question')
    if question is not None:
        if not isinstance(question, dict):
            fail('Invalid owner question')
        for key in ('text', 'reason', 'scope'):
            text(question.get(key), 'question ' + key, 2000)
        return body
    scores = body.get('option_scores')
    if not isinstance(scores, dict) or set(scores) != {o['id'] for o in b['options']}:
        fail('Score every existing option')
    for score in scores.values():
        number(score, 10, 'option score')
    number(body.get('pillar_score'), 10, 'pillar score')
    if card['round'] < 3:
        number(body.get('confidence'), 5, 'confidence')
        if body['confidence'] < 1 or body.get('ruin_risk') not in ('none', 'possible', 'likely'):
            fail('Invalid confidence or ruin risk')
        validate_dag(body.get('tasks'))
    else:
        number(body.get('final_score'), 10, 'final score')
        if body.get('readiness') not in ('READY', 'NEEDS_CONTEXT', 'REVISE') or body.get('vote') not in ('Endorse', 'Endorse with amendment', 'Dissent'):
            fail('Invalid readiness or vote')
        strings(body.get('amendments'), 'amendments')
        resolved = body.get('resolved_blockers', [])
        if not isinstance(resolved, list):
            fail('Invalid resolved blockers')
        for resolution in resolved:
            if not isinstance(resolution, dict):
                fail('Invalid blocker resolution')
            text(resolution.get('blocker'), 'original blocker')
            text(resolution.get('evidence'), 'reviewed resolution evidence')
    return body


def prompt(db, c, card, b):
    schema = {'role': card['role'], 'round': card['round'], 'revision_id': card['revision_id'], 'summary': 'Assessment with evidence references', 'facts': [], 'assumptions': [], 'unknowns': [], 'blockers': [], 'question': None,
              'option_scores': {o['id']: 7 for o in b['options']}, 'pillar_score': 7}
    if card['round'] < 3:
        schema.update(confidence=3, ruin_risk='none', tasks=[{'id': card['role'] + '-T1', 'title': 'Bounded next deliverable', 'owner': card['role'], 'depends_on': [], 'acceptance': ['Observable acceptance']}])
    else:
        schema.update(final_score=7, readiness='READY', vote='Endorse', amendments=[], resolved_blockers=[])
    instruction = ('Return only a JSON object, no Markdown. This is a read-only council card, never execute actions. '
                   'All scores are assessments 0–10, confidence 1–5. Preserve real disagreement, do not manufacture it. '
                   'In rounds 1 and 2 ruin_risk is exactly one of "none", "possible", "likely" (risk of irreversible harm); put any explanation in assumptions or unknowns, never in ruin_risk. '
                   'facts/assumptions/unknowns/blockers are string arrays; each blocker identifies ID, reason, owner and resolution. '
                   'Prefix every unknown with nonblocking: only when it does not prevent the first task; otherwise use blocking:. Unlabelled unknowns conservatively block readiness. '
                   'If a blocking owner answer is required, set question={text,reason,scope}; do not invent an answer. '
                   'Use question=null otherwise. Tasks need stable IDs, bounded titles, role owner, depends_on and objectively checkable acceptance. '
                   'In rounds 1 and 2, when question=null, tasks must contain at least one bounded planning or read-only review task; tasks=[] is invalid. '
                   'If your specialty needs no implementation, propose a bounded review of the stated deliverable instead of inventing implementation work. '
                   'Round 2 challenges actual earlier claims and proposes candidate tasks, not passed execution. '
                   'Use role-prefixed task IDs for distinct tasks; copy another role task verbatim when agreeing to the same task. '
                   'Every depends_on ID must be a task in your own tasks array; to depend on another role task, copy that task verbatim into your tasks. '
                   'Read any earlier round-2 proposed task graph and integrate it without changing an ID to mean a different task. '
                   'Round 3 reviews the exact candidate, all dependencies and next-task readiness. '
                   'A prior blocker can be resolved only by its own role via resolved_blockers:[{blocker:<exact original blocker text>,evidence:<reviewed concrete evidence>}]. '
                   'Any amendment changing scope/dependencies/acceptance or blocker stays unresolved until a revised review. '
                   'The following is a shape example, not project evidence or a suggested score: ' + store.encoded(schema))
    prior = [{**x, 'body': json.loads(x['body'])} for x in current_cards(db, c['id']) if x['body'] and x['state'] == 'valid' and (card['round'] > 1 or x['round'] < card['round'])]
    if card['round'] == 3:
        # Readiness votes are independent and must fit the context cap with real-size cards:
        # all round-2 cards plus the role's own round-1 card (for exact blocker resolution).
        prior = [x for x in prior if x['round'] == 2 or (x['round'] == 1 and x['role'] == card['role'])]
    answers = [dict(q) for q in db.execute("SELECT role,round,revision_id,scope,text,answer FROM council_question WHERE council_id=? AND revision_id=? AND state='answered'", (c['id'], c['revision_id']))]
    meta = {'id': c['id'], 'revision_id': card['revision_id'], 'round': card['round'], 'card_id': card['id'], 'brief': b, 'cards': prior, 'owner_answers': answers,
            'cruxes': json.loads(c['cruxes']) if c['cruxes'] else None, 'candidate': json.loads(c['candidate']) if c['candidate'] else None}
    return instruction, meta


def derive_cruxes(round_cards):
    result = []
    # Explicit source links keep synthesis auditable; no synthetic dissent.
    preferences = {}
    for card in round_cards:
        body = json.loads(card['body'])
        preferred = max(body['option_scores'], key=body['option_scores'].get)
        preferences.setdefault(preferred, []).append(card)
    if len(preferences) > 1:
        result.append({'question': 'Which option best meets the stated scope?', 'kind': 'option_preference',
                       'source_card_ids': [c['id'] for c in round_cards],
                       'sides': [{'option': o, 'roles': [c['role'] for c in cs]} for o, cs in preferences.items()]})
    for card in round_cards:
        body = json.loads(card['body'])
        for claim in body['unknowns'] + body['blockers']:
            result.append({'question': claim, 'source_card_ids': [card['id']], 'roles': [card['role']], 'kind': 'unresolved_claim'})
    if not result:
        for card in round_cards:
            body = json.loads(card['body'])
            for claim in body['assumptions']:
                result.append({'question': claim, 'source_card_ids': [card['id']], 'roles': [card['role']], 'kind': 'shared_assumption_to_test'})
    return result[:3]


def candidate_for(round_cards, b):
    tasks, byid, conflicts = [], {}, []
    for card in round_cards:
        for task in json.loads(card['body'])['tasks']:
            if task['id'] in byid:
                if byid[task['id']] != task:
                    conflicts.append('Conflicting task definition ' + task['id'] + '; owner: ' + card['role'] + '; resolve: agree task identity and acceptance')
            else:
                byid[task['id']] = task
                tasks.append(task)
    validate_dag(tasks)
    totals = {o['id']: sum(b['weights'][c['role']] * json.loads(c['body'])['option_scores'][o['id']] for c in round_cards) / sum(b['weights'].values()) for o in b['options']}
    selected = max(totals, key=totals.get)
    return {'option': selected, 'scope': b['scope'], 'tasks': tasks, 'blockers': conflicts + [x for c in round_cards for x in json.loads(c['body'])['blockers']], 'source_card_ids': [c['id'] for c in round_cards], 'authorization': {'source': 'Owner council brief', 'scope': 'planning_only'}}


def finalize(db, c, b, all_cards):
    final = [x for x in all_cards if x['round'] == 3]
    bodies = {x['role']: json.loads(x['body']) for x in final}
    weights = b['weights']
    denominator = sum(weights.values())
    scores, arithmetic = {}, {}
    for option in b['options']:
        oid = option['id']
        terms = [{'role': r, 'weight': weights[r], 'score': bodies[r]['option_scores'][oid]} for r in ROLES]
        numerator = sum(t['weight'] * t['score'] for t in terms)
        scores[oid] = round(numerator / denominator, 1)
        arithmetic[oid] = {'terms': terms, 'numerator': numerator, 'denominator': denominator, 'score': scores[oid]}
    candidate = json.loads(c['candidate'])
    option = candidate['option']
    latest = {x['role']: json.loads(x['body']) for x in all_cards if x['round'] == 2}
    spread = max(v['option_scores'][option] for v in bodies.values()) - min(v['option_scores'][option] for v in bodies.values())
    confidence = max(1, min(10, int(sum(v['confidence'] for v in latest.values()) / 7 * 2 + .5) - (1 if spread >= 5 else 0)))
    # Only a role's own review can close its earlier blocker. Proposals and other
    # roles' enthusiasm cannot erase it; candidate task conflicts remain blockers.
    inherited = {r: set() for r in ROLES}
    for previous in all_cards:
        if previous['round'] < 3:
            inherited[previous['role']].update(json.loads(previous['body'])['blockers'])
    blockers = [x for x in candidate['blockers'] if not any(x in inherited[r] for r in ROLES)]
    for role in ROLES:
        body = bodies[role]
        reviewed = {x['blocker'] for x in body.get('resolved_blockers', [])}
        blockers.extend(sorted(inherited[role] - reviewed))
        blockers.extend(body['blockers'])
        for previous in all_cards:
            if previous['role'] == role:
                blockers.extend(role + ': unresolved unknown: ' + u for u in json.loads(previous['body'])['unknowns'] if not u.strip().lower().startswith('nonblocking:'))
        blockers.extend(role + ': amendment requires revised review: ' + a for a in body['amendments'])
        if body['pillar_score'] <= 4:
            blockers.append(role + ': pillar <=4 requires explicit fix or evidenced scope exclusion')
        if any(x['role'] == role and x['round'] < 3 and json.loads(x['body'])['ruin_risk'] == 'likely' for x in all_cards):
            blockers.append(role + ': likely irreversible downside remains unresolved')
        if body['vote'] != 'Endorse':
            blockers.append(role + ': ' + body['vote'])
    label = 'NEEDS_CONTEXT' if any(x['readiness'] == 'NEEDS_CONTEXT' for x in bodies.values()) else 'REVISE' if blockers or any(x['readiness'] != 'READY' for x in bodies.values()) else 'READY'
    tasks = validate_dag(candidate['tasks'])
    first = next((t['id'] for t in tasks if not t['depends_on']), None)
    handoff = {'schema_version': 1, 'purpose': 'implementation-handoff', 'status': label,
               'scope': {'in': [b['objective'], b['scope']], 'out': ['Execution; external tools/accounts/files']},
               'evidence_refs': b['sources'], 'assumptions': [a for c0 in all_cards for a in json.loads(c0['body'])['assumptions']],
               'blockers': list(dict.fromkeys(blockers)), 'decisions': ['Candidate option ' + option + '; reviewed by seven roles'],
               'tasks': tasks, 'first_task_id': first if label == 'READY' else None, 'authorization': candidate['authorization']}
    report = {'status': label, 'option': option, 'scores': scores, 'arithmetic': arithmetic,
              'resolution_support': round(sum(weights[r] * bodies[r]['final_score'] for r in ROLES) / denominator, 1),
              'spread': spread, 'confidence': confidence, 'blockers': handoff['blockers'], 'card_ids': [x['id'] for x in all_cards], 'readiness_is_authorization': False}
    artifact(db, c, 'handoff', handoff)
    artifact(db, c, 'report', report)
    db.execute("UPDATE council SET state='completed' WHERE id=?", (c['id'],))
    # Last write is the completion marker, after report and matching handoff.
    artifact(db, c, 'completion_marker', {'status': label, 'revision_id': c['revision_id'], 'cards': 21, 'completed_at': store.now()})


def pump(db, enqueue):
    """Harvest cards and schedule at most one run per council, no replay/retry.

    enqueue(db, conversation_id, role, text, request_id, council_meta) -> run_id.
    Caller must commit this transaction before its existing queue dispatch.
    """
    for ident in [r[0] for r in db.execute('SELECT id FROM council').fetchall()]:
        if store.archived_council(db, ident):
            continue
        c = sync_context(db, ident)
        if c['state'] in ('context_changed', 'completed', 'stopped', 'budget_exhausted', 'incomplete'):
            continue
        linked = [x for x in current_cards(db, ident) if x['state'] == 'queued']
        for card in linked:
            run = db.execute('SELECT r.*,m.text AS output FROM run r LEFT JOIN message m ON m.id=r.message_id WHERE r.id=?', (card['run_id'],)).fetchone()
            if run['state'] in ACTIVE:
                continue
            if run['state'] != 'completed':
                db.execute("UPDATE council_card SET state='failed',error=? WHERE id=?", (run['error'] or run['state'], card['id']))
                state = 'needs_reconciliation' if run['state'] == 'needs_reconciliation' else 'incomplete'
                db.execute('UPDATE council SET state=? WHERE id=?', (state, ident))
                continue
            try:
                body = json.loads(run['output'])
                validate_card(body, card, c, revision(db, c)['brief'])
            except (ValueError, TypeError, KeyError) as error:
                db.execute("UPDATE council_card SET state='invalid',error=? WHERE id=?", (str(error)[:500], card['id']))
                db.execute("UPDATE council SET state='incomplete' WHERE id=?", (ident,))
                continue
            db.execute('UPDATE council_card SET state=?,body=? WHERE id=?', ('question' if body.get('question') else 'valid', store.encoded(body), card['id']))
            if body.get('question'):
                q = body['question']
                db.execute('INSERT INTO council_question VALUES (?,?,?,?,?,?,?,?,?,?,?)', (store.uid(), ident, card['id'], card['role'], card['round'], card['revision_id'], q['scope'], q['text'], q['reason'], 'pending', None))
                db.execute("UPDATE council SET state='waiting_for_input' WHERE id=?", (ident,))
        c = row(db, ident)
        if c['state'] != 'running':
            # Unknown and stop remain durable; no capability can silently clear them.
            if c['state'] == 'stop_requested' and db.execute("SELECT 1 FROM run r JOIN council_card cc ON cc.run_id=r.id WHERE cc.council_id=? AND r.state='needs_reconciliation'", (ident,)).fetchone():
                db.execute("UPDATE council SET state='needs_reconciliation',stop_state='remote_unverified' WHERE id=?", (ident,))
            continue
        b = revision(db, c)['brief']
        valid = [x for x in current_cards(db, ident) if x['state'] == 'valid']
        rnd = c['round']
        round_cards = [x for x in valid if x['round'] == rnd]
        if len(round_cards) == 7 and {x['role'] for x in round_cards} == set(ROLES):
            if rnd == 1:
                artifact(db, c, 'cruxes', derive_cruxes(round_cards))
            elif rnd == 2:
                try:
                    artifact(db, c, 'candidate', candidate_for(round_cards, b))
                except Error as error:
                    db.execute("UPDATE council SET state='incomplete' WHERE id=?", (ident,))
                    db.execute('UPDATE council_card SET error=? WHERE id=?', (error.message, round_cards[-1]['id']))
                    continue
            else:
                finalize(db, c, b, valid)
                continue
            rnd += 1
            db.execute('UPDATE council SET round=? WHERE id=?', (rnd, ident))
            c = row(db, ident)
            for role in ROLES:
                add_card(db, c, role, rnd)
        if any(x['state'] == 'queued' for x in current_cards(db, ident)):
            continue
        if store.remote_outcome_unknown(db) or store.runtime_dispatch_blocker(db):
            continue
        pending = [x for x in current_cards(db, ident) if x['round'] == rnd and x['state'] == 'pending']
        if not pending:
            continue
        if c['attempts'] >= c['max_runs']:
            db.execute("UPDATE council SET state='budget_exhausted' WHERE id=?", (ident,))
            continue
        card = sorted(pending, key=lambda x: ROLES.index(x['role']))[0]
        instruction, meta = prompt(db, c, card, b)
        try:
            # Savepoint protects a known completed run if context construction fails.
            db.execute('SAVEPOINT council_enqueue')
            runid = enqueue(db, c['conversation_id'], card['role'], instruction, 'council-card-' + card['id'], meta)
            db.execute('RELEASE council_enqueue')
        except (OverflowError, ValueError, OSError) as error:
            db.execute('ROLLBACK TO council_enqueue')
            db.execute('RELEASE council_enqueue')
            db.execute("UPDATE council_card SET state='failed',error=? WHERE id=?", (str(error)[:500], card['id']))
            db.execute("UPDATE council SET state='incomplete' WHERE id=?", (ident,))
            continue
        db.execute("UPDATE council_card SET state='queued',run_id=? WHERE id=?", (runid, card['id']))
        db.execute('UPDATE council SET attempts=attempts+1 WHERE id=?', (ident,))
