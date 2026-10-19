"""Neutral controlled-output fixtures. These checks are not real provider evidence."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import council
import store


def brief(**changes):
    return {'objective': 'Scegliere un formato per note di prova', 'scope': 'Solo piano per fixture neutra',
            'sources': ['owner: fixture neutra'], 'options': [{'id': 'A', 'label': 'Lista breve'}, {'id': 'B', 'label': 'Tabella'}],
            'weight_reason': 'Tutti i ruoli hanno pari rilevanza nella prova', 'max_runs': 35, **changes}


class FixtureAdapter:
    """Existing Worker transport fixture, usable by local browser integration gates.

    question_once asks Product in discovery once per adapter lifetime. changes may
    override the QA final card to verify blocker/amendment behavior.
    """
    def __init__(self, question_once=False, changes=None):
        self.question_once = question_once
        self.asked = False
        self.changes = changes or {}
        self.prompts = []

    def execute(self, prompt, on_event, stop_event, timeout):
        self.prompts.append(prompt)
        data = json.loads(prompt)['authorized_data']
        meta, role = data['council'], data['worker_id']
        body = {'role': role, 'round': meta['round'], 'revision_id': meta['revision_id'],
                'summary': 'Valutazione fixture trasporto: non risposta provider reale',
                'facts': ['owner: fixture neutra'], 'assumptions': ['A1: formato da validare; owner ux'], 'unknowns': [], 'blockers': [], 'question': None,
                'option_scores': {o['id']: 8 - i for i, o in enumerate(meta['brief']['options'])}, 'pillar_score': 8}
        if meta['round'] < 3:
            body.update(confidence=4, ruin_risk='none', tasks=[{'id': 'T1', 'title': 'Preparare una nota fixture', 'owner': 'product', 'depends_on': [], 'acceptance': ['La nota contiene titolo e una voce fixture']}])
        else:
            body.update(final_score=8, readiness='READY', vote='Endorse', amendments=[])
            if role == 'qa':
                body.update(self.changes)
        if self.question_once and not self.asked and meta['round'] == 1 and role == 'product':
            self.asked = True
            body['question'] = {'text': 'Quale ordine usare?', 'reason': 'Serve per scegliere formato', 'scope': 'Ordine nota fixture'}
        return {'state': 'completed', 'text': store.encoded(body), 'usage': {'input_tokens': 1, 'output_tokens': 1}, 'provider_thread_id': 'fixture-council'}


class CouncilTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'fixture.sqlite3'
        store.initialize(self.path)
        self.db = store.connect(self.path)
        if self.db.execute('PRAGMA user_version').fetchone()[0] < 3:
            self.db.executescript((store.ROOT / 'migrations/003.sql').read_text())
        self.meta = {}
        self.session = council.create(self.db, {'request_id': 'fixture-start', 'conversation_id': 'product-room', 'brief': brief()})
        self.cid = self.session['id']
        self.db.commit()

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def enqueue(self, db, cid, role, instruction, request_id, meta):
        self.assertNotIn('PRIVATE_SENTINEL', instruction + store.encoded(meta))
        runid = store.uid()
        db.execute('INSERT INTO request VALUES (?,?,?,?)', (request_id, cid, '{}', store.now()))
        db.execute('INSERT INTO message(id,conversation_id,author,text,request_id,mode,created_at) VALUES (?,?,NULL,?,?,?,?)', (store.uid(), cid, instruction, request_id, 'owner', store.now()))
        version = db.execute('SELECT active_profile FROM worker WHERE id=?', (role,)).fetchone()[0]
        db.execute('INSERT INTO run(id,request_id,worker_id,profile_version,state,manifest,mode,prompt) VALUES (?,?,?,?,?,?,?,?)', (runid, request_id, role, version, 'queued', store.encoded({'council': meta}), 'real', instruction))
        self.meta[runid] = meta
        return runid

    def pump(self):
        council.pump(self.db, self.enqueue)
        self.db.commit()
        return council.get(self.db, self.cid)

    def body(self, card, **changes):
        result = {'role': card['role'], 'round': card['round'], 'revision_id': card['revision_id'],
                  'summary': 'Valutazione fixture con fonte owner', 'facts': ['owner: fixture neutra'], 'assumptions': ['A1: formato da validare; owner ux'], 'unknowns': [], 'blockers': [], 'question': None,
                  'option_scores': {'A': 8, 'B': 6}, 'pillar_score': 8}
        if card['round'] < 3:
            result.update(confidence=4, ruin_risk='none', tasks=[{'id': 'T1', 'title': 'Preparare una nota fixture', 'owner': 'product', 'depends_on': [], 'acceptance': ['La nota contiene titolo e una voce fixture']}])
        else:
            result.update(final_score=8, readiness='READY', vote='Endorse', amendments=[])
        result.update(changes)
        return result

    def queued(self):
        return next(c for c in council.get(self.db, self.cid)['cards'] if c['state'] == 'queued')

    def complete(self, card=None, **changes):
        card = card or self.queued()
        run = self.db.execute('SELECT * FROM run WHERE id=?', (card['run_id'],)).fetchone()
        mid = store.uid()
        self.db.execute('INSERT INTO message(id,conversation_id,author,text,request_id,mode,created_at) VALUES (?,?,?,?,?,?,?)', (mid, self.session['conversation_id'], card['role'], store.encoded(self.body(card, **changes)), run['request_id'], 'real', store.now()))
        self.db.execute("UPDATE run SET state='completed',message_id=? WHERE id=?", (mid, run['id']))
        return self.pump()

    def finish(self, **final_changes):
        self.pump()
        for _ in range(30):
            s = council.get(self.db, self.cid)
            if s['state'] != 'running':
                return s
            card = self.queued()
            self.complete(card, **(final_changes if card['round'] == 3 and card['role'] == 'qa' else {}))
        self.fail('Council did not stop within finite fixture budget')

    def test_complete_21_cards_marker_last_and_recomputable_arithmetic(self):
        s = self.finish()
        self.assertEqual(s['state'], 'completed')
        self.assertEqual(s['completed'], 21)
        self.assertEqual(s['attempts'], 21)
        self.assertEqual(s['report']['status'], 'READY')
        self.assertEqual(s['handoff']['status'], 'READY')
        self.assertEqual(s['handoff']['authorization']['scope'], 'planning_only')
        self.assertEqual(s['report']['arithmetic']['A']['numerator'], 56)
        self.assertEqual(s['report']['arithmetic']['A']['denominator'], 7)
        self.assertEqual(s['report']['scores']['A'], 8)
        artifacts = self.db.execute('SELECT kind FROM council_artifact WHERE council_id=? ORDER BY seq', (self.cid,)).fetchall()
        self.assertEqual([r[0] for r in artifacts][-3:], ['handoff', 'report', 'completion_marker'])
        self.assertTrue(s['cruxes'][0]['source_card_ids'])
        self.assertEqual(set(self.meta[next(iter(self.meta))]['brief']['weights']), set(council.ROLES))

    def test_blocker_and_material_amendment_dominate_high_score(self):
        s = self.finish(blockers=['Q1: acceptance missing; owner qa; resolve provide observed check'], amendments=['Change acceptance before start'])
        self.assertEqual(s['report']['status'], 'REVISE')
        self.assertEqual(s['report']['scores']['A'], 8)
        self.assertIsNone(s['handoff']['first_task_id'])
        self.assertTrue(any('amendment' in b for b in s['handoff']['blockers']))

    def test_question_persists_restart_dedup_no_replay_old_revision_conflict(self):
        self.pump()
        card = self.queued()
        self.complete(card, question={'text': 'Quale ordine usare?', 'reason': 'Serve per scegliere formato', 'scope': 'Ordine nota fixture'})
        self.db.close()
        self.db = store.connect(self.path)
        s = council.get(self.db, self.cid)
        self.assertEqual(s['state'], 'waiting_for_input')
        attempts = s['attempts']
        q = s['questions'][0]
        payload = {'request_id': 'answer-1', 'question_id': q['id'], 'revision_id': s['revision_id'], 'answer': 'Ordine alfabetico'}
        council.answer(self.db, self.cid, payload)
        council.answer(self.db, self.cid, payload)
        self.pump()
        self.assertEqual(council.get(self.db, self.cid)['attempts'], attempts + 1)
        self.assertEqual(len([c for c in council.get(self.db, self.cid)['cards'] if c['role'] == card['role'] and c['state'] != 'stale']), 1)
        self.assertEqual(self.meta[self.queued()['run_id']]['owner_answers'][0]['answer'], 'Ordine alfabetico')
        before = council.get(self.db, self.cid)
        council.revise(self.db, self.cid, {'request_id': 'revision-1', 'expected_revision': before['revision_id'], 'brief': brief(scope='Piano per nota con titolo'), 'reason': 'Nuovo requisito fixture', 'impacted_roles': ['product']})
        with self.assertRaises(council.Error) as error:
            council.answer(self.db, self.cid, {**payload, 'request_id': 'late-answer'})
        self.assertEqual(error.exception.code, 'revision_conflict')

    def test_empty_tasks_invalid_then_explicit_revision_preserves_valid_discovery_and_budget(self):
        self.pump()
        self.complete()
        self.complete()
        bad = self.queued()
        self.assertEqual(bad['role'], 'tech')
        failed = self.complete(bad, tasks=[])
        self.assertEqual(failed['state'], 'incomplete')
        self.assertEqual(failed['attempts'], 3)
        self.assertIsNone(failed['completion_marker'])
        valid_ids = {c['id'] for c in failed['cards'] if c['state'] == 'valid'}
        self.assertEqual(len(valid_ids), 2)
        original = self.db.execute('SELECT m.text FROM run r JOIN message m ON m.id=r.message_id WHERE r.id=?', (bad['run_id'],)).fetchone()[0]
        self.assertEqual(json.loads(original)['tasks'], [])
        revision = {'request_id': 'empty-tasks-revision', 'expected_revision': failed['revision_id'],
            'brief': brief(max_runs=22), 'reason': 'Known completed Tech card omitted required tasks', 'impacted_roles': ['tech']}
        updated = council.revise(self.db, self.cid, revision)
        self.assertEqual(updated['attempts'], 3)
        self.assertEqual(updated['max_runs'], 22)
        self.assertEqual({c['id'] for c in updated['cards'] if c['state'] == 'valid'}, valid_ids)
        repeated = council.revise(self.db, self.cid, revision)
        self.assertEqual(repeated['revision_id'], updated['revision_id'])
        self.assertEqual(repeated['attempts'], 3)
        finished = self.finish()
        self.assertEqual(finished['state'], 'completed')
        self.assertEqual(finished['attempts'], 22)
        self.assertEqual(finished['completed'], 21)
        self.assertEqual(self.db.execute('SELECT m.text FROM run r JOIN message m ON m.id=r.message_id WHERE r.id=?', (bad['run_id'],)).fetchone()[0], original)

    def test_missing_invalid_card_stops_barrier_without_invention(self):
        self.pump()
        for _ in range(6):
            self.complete()
        self.assertEqual(council.get(self.db, self.cid)['round'], 1)
        s = self.complete(role='secretary')
        self.assertEqual(s['state'], 'incomplete')
        self.assertEqual(s['completed'], 6)
        self.assertEqual(s['failed'], 1)
        self.assertIsNone(s['completion_marker'])
        self.assertFalse(any(c['round'] == 2 for c in s['cards']))
        self.pump()
        self.assertEqual(council.get(self.db, self.cid)['attempts'], 7)

    def test_legacy_failed_revision_is_read_only_blocked(self):
        # Build the linked run through the normal council pump.
        from queue_worker import enqueue_council
        council.pump(self.db, enqueue_council)
        card = next(x for x in council.get(self.db, self.cid)['cards'] if x['run_id'])
        self.db.execute("UPDATE run SET state='failed',error='provider_error' WHERE id=?", (card['run_id'],))
        self.db.execute("INSERT INTO run_event(run_id,kind,data,created_at) VALUES (?,?,?,?)",
                        (card['run_id'], 'failed', store.encoded({'submitted': True}), store.now()))
        before = council.get(self.db, self.cid)
        with self.assertRaises(council.Error) as error:
            council.revise(self.db, self.cid, {'request_id': 'legacy-revision', 'expected_revision': before['revision_id'],
                'brief': brief(), 'reason': 'Do not replay', 'impacted_roles': ['product']})
        self.assertEqual(error.exception.code, 'needs_reconciliation')
        self.assertEqual(council.get(self.db, self.cid)['revision_id'], before['revision_id'])

    def test_selective_revision_keeps_unaffected_discovery_invalidates_dependents(self):
        self.finish()
        s = council.get(self.db, self.cid)
        oldcards = {c['id']: c for c in s['cards']}
        updated = council.revise(self.db, self.cid, {'request_id': 'revision-2', 'expected_revision': s['revision_id'], 'brief': brief(scope='Piano nota fixture senza date'), 'reason': 'Scope cambiato', 'impacted_roles': ['ux']})
        self.assertIsNone(updated['report'])
        self.assertIsNone(updated['completion_marker'])
        self.assertEqual(updated['completed'], 6)
        self.assertEqual(updated['stale'], 15)
        self.assertEqual(len(updated['revisions']), 2)
        self.assertTrue(updated['revisions'][-1]['diff']['scope'])
        for card in updated['cards']:
            if card['id'] in oldcards and card['round'] == 1 and card['role'] != 'ux':
                self.assertEqual(card['state'], 'valid')
        self.pump()
        self.assertEqual(self.queued()['role'], 'ux')

    def test_dag_rejects_missing_and_cyclic_dependencies(self):
        for deps in (['missing'], ['T1']):
            with self.assertRaises(council.Error):
                council.validate_dag([{'id': 'T1', 'title': 'Fixture', 'owner': 'product', 'depends_on': deps, 'acceptance': ['Observed']}])

    def test_context_change_revokes_completed_ready_and_preserves_history(self):
        self.finish()
        pid = store.uid()
        self.db.execute('INSERT INTO project VALUES (?,?)', (pid, 'Fixture shared'))
        self.db.execute('INSERT INTO brief_revision VALUES (?,?,?,?,?)', (store.uid(), pid, 1, 'Nuovo contesto fixture', store.now()))
        self.db.execute('INSERT INTO context_grant(project_id,conversation_id,active) VALUES (?,\'product-room\',1)', (pid,))
        s = council.get(self.db, self.cid)
        self.assertEqual(s['state'], 'context_changed')
        self.assertIsNone(s['completion_marker'])
        self.assertEqual(s['stale'], 21)
        self.assertEqual(self.db.execute("SELECT count(*) FROM council_artifact WHERE state='stale'").fetchone()[0], 5)

    def test_stop_queued_confirmed_active_unknown_no_replay(self):
        self.pump()
        card = self.queued()
        self.db.execute("UPDATE run SET state='running' WHERE id=?", (card['run_id'],))
        s = council.stop(self.db, self.cid)
        self.assertEqual(s['state'], 'stop_requested')
        self.assertEqual(s['stop_state'], 'remote_unverified')
        self.db.execute("UPDATE run SET state='needs_reconciliation' WHERE id=?", (card['run_id'],))
        s = self.pump()
        self.assertEqual(s['state'], 'needs_reconciliation')
        attempts = s['attempts']
        self.pump()
        self.assertEqual(council.get(self.db, self.cid)['attempts'], attempts)
        self.assertIsNone(s['completion_marker'])

    def test_budget_exhausted_after_question_never_false_ready(self):
        self.db.execute('UPDATE council SET max_runs=21 WHERE id=?', (self.cid,))
        self.pump()
        card = self.queued()
        self.complete(card, question={'text': 'Formato?', 'reason': 'Input necessario', 'scope': 'Fixture'})
        s = council.get(self.db, self.cid)
        council.answer(self.db, self.cid, {'request_id': 'budget-answer', 'question_id': s['questions'][0]['id'], 'revision_id': s['revision_id'], 'answer': 'Lista'})
        s = self.finish()
        self.assertEqual(s['state'], 'budget_exhausted')
        self.assertEqual(s['attempts'], 21)
        self.assertIsNone(s['completion_marker'])
        self.assertEqual(s['completed'], 20)

    def test_create_dedup_weights_and_signature_constraints(self):
        payload = {'request_id': 'fixture-start', 'conversation_id': 'product-room', 'brief': brief()}
        self.assertEqual(council.create(self.db, payload)['id'], self.cid)
        with self.assertRaises(council.Error):
            council.create(self.db, {**payload, 'brief': brief(scope='Diverso')})
        with self.assertRaises(council.Error):
            council.brief_data(brief(weights={r: 0 for r in council.ROLES}))
        self.assertEqual(self.db.execute("SELECT count(*) FROM membership WHERE conversation_id=?", (self.session['conversation_id'],)).fetchone()[0], 7)

    def test_enqueue_failure_keeps_completed_card_and_no_partial_acceptance(self):
        self.pump()
        first = self.queued()
        self.complete(first)
        second = self.queued()
        # Simulate a recovered known second output, then fail next context build.
        run = self.db.execute('SELECT * FROM run WHERE id=?', (second['run_id'],)).fetchone()
        mid = store.uid()
        self.db.execute('INSERT INTO message(id,conversation_id,author,text,request_id,mode,created_at) VALUES (?,?,?,?,?,?,?)', (mid, self.session['conversation_id'], second['role'], store.encoded(self.body(second)), run['request_id'], 'real', store.now()))
        self.db.execute("UPDATE run SET state='completed',message_id=? WHERE id=?", (mid, run['id']))
        def broken(db, cid, role, instruction, rid, meta):
            db.execute('INSERT INTO request VALUES (?,?,?,?)', (rid, cid, '{}', store.now()))
            raise OverflowError('Fixture context cap')
        council.pump(self.db, broken)
        self.db.commit()
        s = council.get(self.db, self.cid)
        self.assertEqual(s['state'], 'incomplete')
        self.assertEqual(s['completed'], 2)
        self.assertEqual(self.db.execute('SELECT count(*) FROM request').fetchone()[0], 2)
        self.assertEqual(self.db.execute('SELECT state FROM run WHERE id=?', (run['id'],)).fetchone()[0], 'completed')

    def test_global_unknown_blocks_new_council_submission(self):
        self.pump()
        first = self.queued()
        self.db.execute("UPDATE run SET state='needs_reconciliation' WHERE id=?", (first['run_id'],))
        second = council.create(self.db, {'request_id': 'second-council', 'conversation_id': 'product-room', 'brief': brief()})
        self.pump()
        self.assertEqual(council.get(self.db, second['id'])['attempts'], 0)
        self.assertEqual(self.db.execute('SELECT count(*) FROM run').fetchone()[0], 1)

    def test_owner_review_can_resolve_own_prior_blocker_only(self):
        self.pump()
        blocker = 'Q1: missing note example; owner product; resolve inspect fixture note'
        self.complete(blockers=[blocker])
        s = self.finish(resolved_blockers=[{'blocker': blocker, 'evidence': 'Another role cannot close product blocker'}])
        self.assertEqual(s['report']['status'], 'REVISE')
        self.assertIn(blocker, s['report']['blockers'])

    def test_same_role_resolution_review_retains_original_history(self):
        self.pump()
        blocker = 'Q1: missing note example; owner product; resolve inspect fixture note'
        self.complete(blockers=[blocker])
        for _ in range(21):
            s = council.get(self.db, self.cid)
            if s['state'] != 'running':
                break
            card = self.queued()
            changes = {'resolved_blockers': [{'blocker': blocker, 'evidence': 'owner: supplied fixture note example was reviewed'}]} if card['round'] == 3 and card['role'] == 'product' else {}
            self.complete(card, **changes)
        s = council.get(self.db, self.cid)
        self.assertEqual(s['report']['status'], 'READY')
        self.assertEqual(s['cards'][0]['body']['blockers'], [blocker])
        self.assertEqual(s['handoff']['blockers'], [])

    def test_prompt_states_ruin_risk_values(self):
        # 8.5: a real QA card twice wrote prose in ruin_risk; the instruction must name the accepted values.
        self.pump()
        prompt = self.db.execute('SELECT prompt FROM run WHERE id=?', (self.queued()['run_id'],)).fetchone()[0]
        self.assertIn('ruin_risk is exactly one of "none", "possible", "likely"', prompt)
        self.assertIn('Every depends_on ID must be a task in your own tasks array', prompt)
        self.complete(ruin_risk='Non stimabile senza compiti concreti')
        self.assertEqual(council.get(self.db, self.cid)['state'], 'incomplete')

    def test_round_three_sees_round_two_and_own_round_one_only(self):
        # 8.5: with real-size cards the full 14-card history exceeded the 96000-byte cap.
        s = self.pump()
        while s['round'] < 3:
            s = self.complete()
        card = self.queued()
        cards = self.meta[card['run_id']]['cards']
        self.assertEqual(sorted(x['role'] for x in cards if x['round'] == 2), sorted(council.ROLES))
        self.assertEqual([x['role'] for x in cards if x['round'] == 1], [card['role']])
        self.assertFalse([x for x in cards if x['round'] == 3])
        s = self.complete()
        self.assertFalse([x for x in self.meta[self.queued()['run_id']]['cards'] if x['round'] == 3])

    def test_dependency_outside_own_tasks_is_rejected(self):
        # 8.5: a real UX round-2 card depended on another role task without copying it.
        self.pump()
        self.complete(tasks=[{'id': 'ux-T2', 'title': 'Review', 'owner': 'ux', 'depends_on': ['product-T2'], 'acceptance': ['Checked']}])
        self.assertEqual(council.get(self.db, self.cid)['state'], 'incomplete')

    def test_no_old_answer_enters_new_revision_prompt(self):
        self.pump()
        self.complete(question={'text': 'Quale ordine?', 'reason': 'Serve una scelta', 'scope': 'Fixture ordine'})
        s = council.get(self.db, self.cid)
        council.answer(self.db, self.cid, {'request_id': 'answer-old', 'question_id': s['questions'][0]['id'], 'revision_id': s['revision_id'], 'answer': 'OLD_ANSWER_SENTINEL'})
        s = council.get(self.db, self.cid)
        council.revise(self.db, self.cid, {'request_id': 'new-requirement', 'expected_revision': s['revision_id'], 'brief': brief(scope='Nuovo requisito fixture'), 'reason': 'Owner revisione esplicita', 'impacted_roles': ['product']})
        self.pump()
        meta = self.meta[self.queued()['run_id']]
        self.assertEqual(meta['owner_answers'], [])
        self.assertNotIn('OLD_ANSWER_SENTINEL', store.encoded(meta))
        self.assertEqual(council.get(self.db, self.cid)['questions'][0]['answer'], 'OLD_ANSWER_SENTINEL')

    def test_queued_stop_has_no_runtime_start_and_no_marker(self):
        self.pump()
        s = council.stop(self.db, self.cid)
        self.assertEqual(s['state'], 'stopped')
        self.assertEqual(s['stop_state'], 'confirmed_before_dispatch')
        self.pump()
        self.assertEqual(self.db.execute('SELECT state FROM run').fetchone()[0], 'cancelled')
        self.assertEqual(council.get(self.db, self.cid)['attempts'], 1)
        self.assertIsNone(s['completion_marker'])

    def test_option_disagreement_crux_has_actual_sources(self):
        fixture = []
        for role in ('product', 'ux'):
            card = {'id': role, 'role': role, 'round': 1, 'revision_id': self.session['revision_id']}
            body = self.body(card, assumptions=[], option_scores={'A': 9 if role == 'product' else 4, 'B': 4 if role == 'product' else 9})
            fixture.append({**card, 'body': store.encoded(body)})
        crux = council.derive_cruxes(fixture)[0]
        self.assertEqual(crux['kind'], 'option_preference')
        self.assertEqual(crux['source_card_ids'], ['product', 'ux'])
        self.assertEqual(crux['sides'][0], {'option': 'A', 'roles': ['product']})

    def test_worker_existing_transport_path_full_council(self):
        from queue_worker import Worker
        # Commit acceptance before Worker opens its own connection.
        self.db.commit()
        adapter = FixtureAdapter()
        worker = Worker(self.path, adapter)
        for _ in range(23):
            if not worker.tick():
                break
        s = council.get(self.db, self.cid)
        self.assertEqual(s['state'], 'completed')
        self.assertEqual(s['report']['status'], 'READY')
        self.assertEqual(len(adapter.prompts), 21)
        self.assertEqual(s['attempts'], 21)
        last = json.loads(adapter.prompts[-1])
        self.assertEqual(last['authorized_data']['history'], [])
        self.assertIn('carta del consiglio', last['policy'])
        self.assertNotIn('non un council', last['policy'])
        manifests = [json.loads(r[0]) for r in self.db.execute('SELECT manifest FROM run')]
        self.assertTrue(all(m['council']['id'] == self.cid for m in manifests))
        self.assertTrue(all(m['tools'] == [] for m in manifests))


if __name__ == '__main__':
    unittest.main()
