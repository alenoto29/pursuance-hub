"""Browser acceptance of local fixtures, not runtime/provider or physical-device proof."""
import json
import traceback
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

OUT = Path(__file__).resolve().parent
RESULTS = []
ERRORS = []
REQUESTS = []


def check(name, test):
    try:
        detail = test()
        RESULTS.append({'check': name, 'status': 'PASS', 'detail': detail or 'Observed in Chrome headless'})
    except Exception as exc:
        RESULTS.append({'check': name, 'status': 'FAIL', 'detail': str(exc), 'traceback': traceback.format_exc()})
    print(RESULTS[-1]['status'], name, flush=True)


def assert_that(value, detail):
    assert value, detail


def action(page, name, **attrs):
    selector = f'[data-action="{name}"]'
    for key, value in attrs.items():
        selector += f'[data-{key}="{value}"]'
    return page.locator(selector)


def write_results():
    payload = {'timestamp_utc': datetime.now(timezone.utc).isoformat(),
               'environment': 'Chrome headless, local HTTP fixture, Python Playwright; no physical iPhone or real AI',
               'results': RESULTS, 'page_errors': ERRORS, 'requests': REQUESTS}
    (OUT / 'browser-results.json').write_text(json.dumps(payload, indent=2, ensure_ascii=False))
    lines = ['# Browser QA evidence', '', payload['environment'], '', payload['timestamp_utc'], '', '| Check | Result |', '|---|---|']
    lines.extend(f"| {r['check']} | {r['status']} |" for r in RESULTS)
    lines += ['', 'Failed checks:'] + [f"- {r['check']}: {r['detail']}" for r in RESULTS if r['status'] == 'FAIL']
    (OUT / 'browser-results.md').write_text('\n'.join(lines) + '\n')


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless=True)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000}, reduced_motion='reduce')
        page.on('pageerror', lambda error: ERRORS.append(str(error)))
        page.on('console', lambda msg: ERRORS.append('console: '+msg.text) if msg.type == 'error' else None)
        page.on('request', lambda req: REQUESTS.append(req.url))
        def reset(variant='A'):
            page.goto('http://127.0.0.1:4733/')
            expect(page.locator('#draft')).to_be_visible()
            if variant == 'B': action(page, 'variant', value='B').click()
        def nav(cid): action(page, 'navigate', id=cid).first.click()
        def send(text, scenario='success'):
            page.locator('#draft').fill(text)
            page.locator('#scenario').select_option(scenario)
            page.locator('.send-btn').click()
        def finish(): expect(page.locator('.inline-status')).to_have_count(0, timeout=4000)
        def close(): page.keyboard.press('Escape')
        def overflow():
            assert_that(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Horizontal document overflow')
        reset()
        def profiles():
            for rid in ['product','ux','tech','frontend','backend','qa','delivery','secretary']:
                nav('dm-'+rid)
                action(page, 'profile', id=rid).first.click()
                expect(page.locator('#modal')).to_contain_text('Fixture statica')
                action(page, 'open-dm', id=rid).click()
                send('Parere QA fixture @backend')
                finish()
                assert_that(page.locator('.message').last.locator('.avatar').get_attribute('data-role') == rid, 'Wrong DM responder '+rid)
                expect(page.locator('.message').last).to_contain_text('Simulata')
        check('Eight profiles, private DM attribution and simulation labels', profiles)
        def routing():
            reset(); nav('room'); before=page.locator('.message').count()
            send('Citazione @qa @tech non selezionata'); finish()
            assert_that(page.locator('.message').count()==before+2, 'Text mention triggered extra responders')
            expect(page.locator('.message').last.locator('.author')).to_have_text('Head of Product · Ponytail')
            action(page, 'recipients').click()
            page.locator('[name=recipient][value=tech]').check(); page.locator('[name=recipient][value=qa]').check()
            action(page, 'save-recipients').click(); before=page.locator('.message').count()
            send('Solo i destinatari selezionati'); finish()
            assert_that(page.locator('.message').count()==before+3, 'Selected recipient count wrong')
            authors=page.locator('.message .author').all_text_contents()[-2:]
            assert_that(set(authors)=={'Tech Lead','QA Engineer'}, str(authors))
            action(page, 'group').first.click(); page.locator('#group-name').fill('QA mobile')
            page.locator('[name=member][value=ux]').check(); page.locator('[name=member][value=frontend]').check()
            page.locator('#coordinator').select_option('ux'); action(page,'save-group').click()
            expect(page.locator('h1')).to_have_text('QA mobile'); expect(page.locator('.subtitle')).to_contain_text('2 colleghi')
            send('Prova coordinatore'); finish(); expect(page.locator('.message').last.locator('.author')).to_have_text('UX Researcher')
        check('Group membership, coordinator and explicit recipient routing', routing)
        def everyone():
            for variant in ('A','B'):
                reset(variant); nav('room')
                expect(action(page,'recipients')).to_contain_text('Tutto il gruppo')
                before=page.locator('.message').count()
                send('Domanda aperta al gruppo'); finish()
                assert_that(page.locator('.message').count()==before+2,'Fallback must produce one response')
                expect(page.locator('.message').last.locator('.author')).to_have_text('Head of Product · Ponytail')
                expect(page.locator('.message').last).to_contain_text('Sono Ponytail')
                action(page,'recipients').click(); action(page,'all-recipients').click()
                expect(page.locator('[name=recipient]:checked')).to_have_count(7)
                action(page,'save-recipients').click()
                before=page.locator('.message').count(); send('Un contributo da ciascuno'); finish()
                assert_that(page.locator('.message').count()==before+8,'All must reply once')
                ids=page.locator('.message > .avatar').evaluate_all('(items)=>items.slice(-7).map(x=>x.dataset.role)')
                assert_that(set(ids)=={'product','ux','tech','frontend','backend','qa','delivery'},str(ids))
                expect(page.locator('#council')).to_have_count(0)
                action(page,'recipients').click(); action(page,'group-discussion').click()
                expect(page.locator('[name=recipient]:checked')).to_have_count(0)
                action(page,'save-recipients').click()
                expect(action(page,'recipients')).to_contain_text('Tutto il gruppo')
        check('A/B open group fallback Ponytail and explicit all-member consultation',everyone)
        def multi_retry():
            reset(); action(page,'recipients').click()
            page.locator('[name=recipient][value=tech]').check(); page.locator('[name=recipient][value=qa]').check()
            action(page,'save-recipients').click(); before=page.locator('.message').count()
            send('Errore dopo primo ruolo', 'error')
            expect(page.locator('.inline-status')).to_contain_text('Errore',timeout=4000)
            assert_that(page.locator('.message').count()==before+2,'First completed role missing')
            first_id=page.locator('.message').last.get_attribute('id')
            action(page,'retry').click(); finish()
            assert_that(page.locator('.message').count()==before+3,'Retry duplicated completed role')
            expect(page.locator('#'+first_id)).to_have_count(1)
            assert_that(set(page.locator('.message .author').all_text_contents()[-2:])=={'Tech Lead','QA Engineer'},'Responder set wrong')
        check('Multi-recipient partial failure retries only unfinished role',multi_retry)
        def draft_scroll():
            reset(); nav('dm-tech')
            for i in range(4): send(('Messaggio lungo per scorrere '+str(i)+'\n')*15); finish()
            page.locator('#draft').fill('Bozza da ritrovare')
            page.locator('.thread').evaluate('(el) => el.scrollTop=175')
            pos=page.locator('.thread').evaluate('(el) => el.scrollTop')
            nav('room'); nav('dm-tech'); page.wait_for_timeout(80)
            expect(page.locator('#draft')).to_have_value('Bozza da ritrovare')
            actual=page.locator('.thread').evaluate('(el) => el.scrollTop')
            assert_that(abs(pos-actual)<3, f'Scroll {pos} -> {actual}')
        check('Draft and meaningful scroll survive DM/group navigation', draft_scroll)
        def share_flow(variant):
            reset(variant); nav('dm-tech')
            msg=page.locator('.message').filter(has_text='nome in codice Girasole')
            msg.locator('[data-action=share]').click(); page.locator('#share-excerpt').fill('nome in codice Girasole')
            action(page,'preview-share').click(); expect(page.locator('#modal')).to_contain_text('nome in codice Girasole'); close()
            nav('room'); expect(page.locator('#main')).not_to_contain_text('Girasole'); expect(page.locator('#context-panel')).not_to_contain_text('Girasole')
            nav('dm-tech'); msg=page.locator('.message').filter(has_text='nome in codice Girasole')
            msg.locator('[data-action=share]').click(); page.locator('#share-excerpt').fill('nome in codice Girasole')
            action(page,'preview-share').click(); action(page,'confirm-share').click()
            expect(page.locator('.message').last.locator('.message-text')).to_have_text('nome in codice Girasole')
            expect(page.locator('.message').last).to_contain_text('Estratto da Tech Lead')
            expect(page.locator('#main')).not_to_contain_text('Non condividerlo con il gruppo.')
            action(page,'variant',value='B').click(); expect(page.locator('#main')).not_to_contain_text('Girasole')
            action(page,'source',message='decision').first.click(); expect(page.locator('#decision')).to_be_focused()
            nav('home'); action(page,'source',message='pending').click(); expect(page.locator('#pending')).to_be_focused()
        for variant in ('A','B'): check(variant+' share preview/cancel/selective copy and inbox sources',lambda v=variant: share_flow(v))
        def projects(variant):
            reset(variant); nav('room'); action(page,'projects').first.click(); action(page,'project').filter(has_text='Nuovo progetto').click()
            page.locator('#project-name').fill('Progetto QA'); page.locator('#project-brief').fill('Brief QA versione uno')
            page.locator('[name=grant][value=room]').check(); page.locator('[name=grant][value=dm-tech]').check()
            action(page,'preview-project').click(); action(page,'save-project').click()
            expect(page.locator('#context-panel')).to_contain_text('Brief QA versione uno')
            nav('dm-ux'); expect(page.locator('#context-panel')).not_to_contain_text('Brief QA')
            nav('dm-tech'); send('Prova manifesto v1'); finish(); expect(page.locator('.message').last).to_contain_text('Progetto QA v1')
            card=page.locator('#context-panel .project-card').filter(has_text='Progetto QA'); card.locator('[data-action=project]').click()
            page.locator('#project-brief').fill('Brief QA versione due'); page.locator('#project-reason').fill('Aggiornamento QA')
            action(page,'preview-project').click(); action(page,'save-project').click(); expect(page.locator('#context-panel')).to_contain_text('BRIEF v2')
            card=page.locator('#context-panel .project-card').filter(has_text='Progetto QA'); card.locator('[data-action=project]').click()
            expect(page.locator('#modal')).to_contain_text('Brief QA versione uno')
            page.locator('[name=grant][value=dm-tech]').uncheck(); action(page,'preview-project').click(); action(page,'save-project').click()
            expect(page.locator('#context-panel')).not_to_contain_text('Progetto QA')
            send('Dopo revoca'); finish(); expect(page.locator('.message').last).to_contain_text('brief: nessuno')
            expect(page.locator('#main')).to_contain_text('Progetto QA v1')
        for variant in ('A','B'): check(variant+' project create/revise/revoke and immutable used context',lambda v=variant: projects(v))
        def states():
            reset(); before=page.locator('.message').count(); send(''); assert_that(page.locator('.message').count()==before,'Empty sent')
            send('x'*4001); expect(page.locator('#draft')).to_have_value('x'*4001); assert_that(page.locator('.message').count()==before,'Oversize sent')
            for scenario in ['error','partial','wait']:
                send('Fixture '+scenario,scenario)
                expect(page.locator('.inline-status')).to_contain_text('Attesa')
                page.locator('#draft').fill('Prossima bozza '+scenario)
                if scenario=='wait': action(page,'stop').click(); expect(page.locator('.inline-status')).to_contain_text('Fermata')
                else: expect(page.locator('.inline-status')).to_contain_text('Errore' if scenario=='error' else 'interrotta',timeout=4000)
                if scenario != 'wait': expect(page.locator('#draft')).to_be_focused()
                count=page.locator('.message').count(); action(page,'retry').click(); finish()
                expect(page.locator('#draft')).to_have_value('Prossima bozza '+scenario)
                assert_that(page.locator('.message').count()==count+(1 if scenario=='error' else 0),'Duplicate retry')
                expect(page.locator('.message').last).not_to_contain_text('Parziale · non finale')
        check('Empty/long rejection, wait/stop, error/partial retry without duplicates or lost draft',states)
        def council(variant):
            reset(variant); nav('room'); action(page,'council').click()
            expect(page.locator('#council')).to_contain_text('waiting_for_input'); assert_that(page.locator('.role-card').count()==7,'Discovery card count')
            page.locator('#owner-answer').fill('Prima risposta in bozza'); action(page,'stop-council').click()
            expect(page.locator('#council')).to_contain_text('stopped'); action(page,'resume-council').click()
            expect(page.locator('#owner-answer')).to_have_value('Prima risposta in bozza'); action(page,'answer-council').click()
            action(page,'next-round').click(); action(page,'next-round').click()
            expect(page.locator('#council')).to_contain_text('READY simulato'); assert_that(page.locator('.role-card').count()==21,'21 cards')
            action(page,'revise-council').click(); page.locator('#revision-reason').fill('Raggiungibilità mobile'); action(page,'save-revision').click()
            cards=page.locator('.council-cards').first.locator('.role-card strong').all_text_contents()
            assert_that(sum('stale' in x for x in cards)==9,'Must invalidate exactly 9 cards')
            assert_that(sum('valid' in x and 'r1' in x for x in cards)==12,'12 unaffected versions must survive')
            expect(page.locator('#council')).not_to_contain_text('READY simulato'); expect(action(page,'report')).to_have_count(0)
            action(page,'resume-council').click(); expect(page.locator('#council')).to_contain_text('waiting_for_input')
            page.locator('#owner-answer').fill('Confermo criterio aggiornato'); action(page,'answer-council').click()
            for _ in range(3): action(page,'next-round').click()
            expect(page.locator('#council')).to_contain_text('READY simulato'); expect(page.locator('#council')).to_contain_text('r1 → r2')
            action(page,'report').click(); expect(page.locator('#modal')).to_contain_text('21 carte valide'); close()
            page.screenshot(path=str(OUT/f'desktop-council-{variant}.png'),full_page=True)
        for variant in ('A','B'): check(variant+' council pause/stop/owner answer/21 cards/selective revision/history',lambda v=variant: council(v))
        def council_grant_recovery():
            reset(); action(page,'council').click()
            page.locator('#owner-answer').fill('Risposta ancora in bozza')
            def grant(enabled):
                action(page,'projects').first.click()
                page.locator('#modal [data-action=project][data-id=studio]').click()
                page.locator('[name=grant][value=room]').set_checked(enabled)
                action(page,'preview-project').click(); action(page,'save-project').click()
            grant(False)
            expect(page.locator('#council')).to_contain_text('blocked')
            grant(True); action(page,'resume-council').click()
            expect(page.locator('#council')).to_contain_text('waiting_for_input')
            expect(page.locator('#owner-answer')).to_have_value('Risposta ancora in bozza')
            expect(action(page,'next-round')).to_have_count(0)
            page.locator('#owner-answer').fill('Risposta confermata'); action(page,'answer-council').click()
            action(page,'next-round').click(); action(page,'next-round').click()
            expect(page.locator('#council')).to_contain_text('READY simulato')
        check('Council grant revoke/restore preserves pending owner question', council_grant_recovery)
        def security_keyboard():
            reset(); nav('dm-tech'); send('<img src=x onerror="window.qaInjected=1"> @qa'); finish()
            assert_that(page.evaluate('window.qaInjected===undefined'),'HTML executed')
            expect(page.locator('.message-text').filter(has_text='<img src=x')).to_have_count(1)
            expect(page.locator('.message img')).to_have_count(0)
            btn=action(page,'profile',id='tech').first; btn.focus(); page.keyboard.press('Enter'); expect(page.locator('#modal')).to_be_visible()
            for _ in range(12):
                page.keyboard.press('Tab'); assert_that(page.evaluate('document.activeElement.closest("dialog") !== null'),'Dialog focus escaped')
            close(); expect(btn).to_be_focused(); page.locator('#draft').fill('Invio tastiera'); page.locator('#draft').press('Control+Enter'); finish()
            expect(page.locator('#main')).to_contain_text('Invio tastiera')
        check('HTML escaped, keyboard send, native dialog focus trap and return', security_keyboard)
        def mobile():
            reset(); page.screenshot(path=str(OUT/'desktop-A.png'),full_page=True); overflow()
            action(page,'variant',value='B').click(); page.screenshot(path=str(OUT/'desktop-B.png'),full_page=True); overflow()
            for width in (390,320):
                page.set_viewport_size({'width':width,'height':844}); overflow()
                action(page,'menu').click(); expect(page.locator('#sidebar')).to_have_class('sidebar open')
                nav('dm-tech'); expect(page.locator('#sidebar')).to_have_class('sidebar'); expect(page.locator('#draft')).to_be_visible()
                action(page,'context').click(); expect(page.locator('#modal')).to_be_visible(); overflow(); close()
                page.screenshot(path=str(OUT/f'mobile-{width}-dm.png'),full_page=True)
                action(page,'variant',value='B').click(); overflow(); page.screenshot(path=str(OUT/f'mobile-{width}-B.png'),full_page=True)
            page.set_viewport_size({'width':1440,'height':1000})
        check('Desktop and 390/320px mobile navigation/context without horizontal overflow',mobile)
        def mobile_keyboard():
            page.set_viewport_size({'width':390,'height':844}); reset()
            assert_that(page.locator('#sidebar').evaluate('(el)=>el.inert'), 'Hidden nav remains keyboard active')
            action(page,'menu').click(); page.keyboard.press('Escape')
            expect(action(page,'menu')).to_be_focused()
            for _ in range(20):
                page.keyboard.press('Tab')
                assert_that(not page.evaluate('!!document.activeElement.closest("#sidebar")'), 'Tab entered hidden sidebar')
            page.screenshot(path=str(OUT/'mobile-fresh-390.png'),full_page=True)
            page.set_viewport_size({'width':1440,'height':1000})
        check('Mobile hidden navigation inert and Escape restores menu focus',mobile_keyboard)
        check('No JavaScript/console errors' ,lambda: assert_that(not ERRORS,str(ERRORS)))
        check('Only local assets requested; no provider/network calls',lambda: assert_that(all(u.startswith('http://127.0.0.1:4733/') for u in REQUESTS),str(REQUESTS)))
        write_results(); browser.close()
    raise SystemExit(1 if any(r['status']=='FAIL' for r in RESULTS) else 0)

if __name__ == '__main__': main()
