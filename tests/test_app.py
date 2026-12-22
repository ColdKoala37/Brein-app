"""Tests voor de Brein-app: tabbladen, aan de beurt, meldingen, kaart, zoeken, instellingen, verversen, offline en beveiliging."""
import base64
import json
import shutil
from datetime import datetime

from conftest import HTML, VERSIE, VOORBEELD, NepGitHub, Server, tekst


def wacht(pg, ms=600):
    pg.wait_for_timeout(ms)


# Tabbladen

def test_projecten_op_telefoon(maak, server):
    pg = maak('telefoon')
    pg.goto(server.url + '#projecten')
    wacht(pg)
    assert tekst(pg, '.pk .titel') == ['Scriptie', 'Fotoboek 2026']
    assert tekst(pg, '#l-rij .chip') == ['Loopt 2', 'Stil 1', 'Klaar 1', 'Alles 4']
    assert tekst(pg, '#l-sub') == ['Voorbeeldinhoud']
    pg.click('#l-rij .chip[data-w="alles"]')
    assert len(tekst(pg, '.pk .titel')) == 4
    pg.click('.pk >> text=Scriptie')
    wacht(pg, 300)
    assert tekst(pg, '.dtitel') == ['Scriptie']
    assert len(pg.query_selector_all('.tijd li')) == 2
    pg.click('#d-terug')
    wacht(pg, 300)
    assert pg.is_visible('#lijst') and not pg.is_visible('#detail')


def test_ideeen_zonder_extra_ruimte(maak, server):
    pg = maak('telefoon')
    pg.goto(server.url + '#ideeen')
    wacht(pg)
    titels = tekst(pg, '.ik .titel')
    assert len(titels) == 4 and titels[0] == 'Widget met projecten'
    # Boven de titel van een ideekaartje staat geen extra marge
    assert pg.eval_on_selector('.ik .ikop', 'e => getComputedStyle(e).marginTop') == '0px'


def test_stroom_filters(maak, server):
    pg = maak('telefoon')
    pg.goto(server.url + '#stroom')
    wacht(pg)
    assert len(pg.query_selector_all('.sr')) > 5
    pg.click('#l-rij .chip[data-w="gedachten"]')
    wacht(pg, 300)
    assert tekst(pg, '.sr .stit') == ['Helder na wandelen', 'Klusjes uitstellen']
    assert set(tekst(pg, '.sr .swat')) == {'nieuwe gedachte'}


def test_stroom_per_item(maak, server):
    data = kopie()
    data['items'] = [
        {'id': 'oud', 'tak': 'projecten', 'titel': 'Oud project', 'sinds': '2026-12-01', 'notities': [
            {'datum': '2026-12-20', 'tekst': 'Vorige keer.'}, {'datum': '2026-12-22', 'tekst': 'Als eerste getypt.'}, {'datum': '2026-12-22', 'tekst': 'Als tweede getypt.'}]},
        {'id': 'idee', 'tak': 'ideeen', 'titel': 'Een idee', 'sinds': '2026-12-22', 'tekst': 'Omschrijving.', 'status': 'klaar', 'notities': [{'datum': '2026-12-22', 'tekst': 'Erbij.'}]},
        {'id': 'taak', 'tak': 'te-doen', 'titel': 'Een taak', 'sinds': '2026-12-22'}]
    pg = eigen(maak, server, 'stroom', NepGitHub(data))
    # Per dag één blok per item: eerst wat die dag nieuw was, met de regels in de volgorde waarin je ze typte
    blokken = """() => [...document.querySelectorAll('#l-body .dag, #l-body .sr')].map((e) => e.classList.contains('dag') ? e.textContent :
      [e.querySelector('.stit').textContent, e.querySelector('.swat').textContent, ...[...e.querySelectorAll('.stxt')].map((x) => x.textContent)])"""
    assert pg.evaluate(blokken) == [
        '22 december', ['Een taak', 'nieuwe taak'], ['Een idee', 'nieuw idee, klaar', 'Omschrijving.', 'Erbij.'], ['Oud project', '2 notities', 'Als eerste getypt.', 'Als tweede getypt.'],
        '20 december', ['Oud project', 'notitie', 'Vorige keer.'], '1 december', ['Oud project', 'nieuw project']]
    pg.click('#l-rij .chip[data-w="notities"]')
    assert pg.evaluate(blokken)[1] == ['Een idee', 'notitie, klaar', 'Erbij.']


def test_notities_in_getypte_volgorde(maak, server):
    data = kopie()
    data['items'] = [{'id': 'p', 'tak': 'projecten', 'titel': 'Project', 'sinds': '2026-12-01', 'notities': [
        {'datum': '2026-12-20', 'tekst': 'Oud.'}, {'datum': '2026-12-22', 'tekst': 'Eerst dit.'}, {'datum': '2026-12-22', 'tekst': 'Dan dit.'}]}]
    pg = eigen(maak, server, 'projecten/p', NepGitHub(data))
    # De nieuwste dag bovenaan, en binnen een dag de volgorde waarin je typte. Op de kaart hetzelfde.
    assert tekst(pg, '.tijd p') == ['Eerst dit.', 'Dan dit.', 'Oud.']
    pg.goto(server.url + '#kaart')
    wacht(pg)
    assert tekst(pg, '.knote span') == ['Eerst dit.', 'Dan dit.', 'Oud.']


def test_links_in_tekst(maak, server):
    data = kopie()
    data['items'] = [{'id': 'p', 'tak': 'projecten', 'titel': 'Project', 'sinds': '2026-12-01', 'waar': 'Zie www.voorbeeld.nl.', 'notities': [
        {'datum': '2026-12-20', 'tekst': 'Kijk op https://example.org/a?b=1&c=2, of (https://example.org/x_(y)).'},
        {'datum': '2026-12-21', 'tekst': 'https://example.org/"onclick="alert(1) en https://example.org/' + 'lang/' * 20}]}]
    pg = eigen(maak, server, 'projecten/p', NepGitHub(data))
    links = pg.eval_on_selector_all('#d-body .link', 'l => l.map(e => [e.getAttribute("href"), e.textContent, e.target, e.rel])')
    assert [x[0] for x in links] == ['https://www.voorbeeld.nl', 'https://example.org/', 'https://example.org/' + 'lang/' * 20, 'https://example.org/a?b=1&c=2', 'https://example.org/x_(y)']
    assert links[0][1] == 'voorbeeld.nl' and links[2][1].endswith('…') and len(links[2][1]) == 48
    assert {(x[2], x[3]) for x in links} == {('_blank', 'noopener noreferrer')}
    # De tekst eromheen blijft staan zoals je hem typte
    assert tekst(pg, '.tijd p')[1] == 'Kijk op example.org/a?b=1&c=2, of (example.org/x_(y)).'


def test_pc_drie_kolommen_en_bord(maak, server):
    pg = maak('pc')
    pg.goto(server.url)
    wacht(pg)
    assert pg.is_visible('#side') and pg.is_visible('#lijst') and pg.is_visible('#detail')
    assert tekst(pg, '.dtitel') == ['Scriptie']
    pg.click('.seg button[data-w="bord"]')
    wacht(pg, 300)
    assert [k.split()[0] for k in tekst(pg, '.kolom h2')] == ['Idee4', 'Loopt2', 'Stil1', 'Klaar1']


# Kaart

def test_kaart_overlapt_niet(maak, server):
    for formaat in ['telefoon', 'pc']:
        pg = maak(formaat)
        pg.goto(server.url + '#kaart')
        wacht(pg, 800)
        for tak in ['Projecten', 'Ideeën', 'Gedachten']:
            knop = pg.query_selector('.kbranch:not([disabled]) >> text=' + tak)
            if knop and knop.get_attribute('aria-expanded') != 'true':
                knop.click()
                wacht(pg, 700)
        assert overlap(pg) == [], formaat


ZICHTBAAR = "[...document.querySelectorAll('#origin .n')].filter(e => !e.disabled && +e.style.opacity > 0.5)"


def test_kaart_begint_leesbaar(maak, server):
    namen = "() => " + ZICHTBAAR + ".map(e => e.className.replace('n k', ''))"
    schaal = "() => +/scale\\(([0-9.]+)/.exec(document.getElementById('origin').style.transform)[1]"
    # Op een telefoon eerst alleen de takken, ook als er de vorige keer van alles openstond
    pg = maak('telefoon', init="localStorage.setItem('brein.open', JSON.stringify({ 't:projecten': true, 't:ideeen': true, 'i:scriptie': true }));")
    pg.goto(server.url + '#kaart')
    wacht(pg, 800)
    assert pg.evaluate(namen) == ['root'] + ['branch'] * 4 and pg.evaluate(schaal) > 0.7
    # Een tik opent de tak en zoomt in
    pg.click('.kbranch >> text=Projecten')
    wacht(pg, 800)
    assert pg.evaluate(namen).count('project') == 4 and pg.evaluate(schaal) > 0.7
    # Op de pc past het wel: daar staat open wat er openstond, en anders de eerste tak
    pg = maak('pc', init="localStorage.setItem('brein.open', JSON.stringify({ 't:gedachten': true }));")
    pg.goto(server.url + '#kaart')
    wacht(pg, 800)
    assert pg.evaluate(namen).count('project') == 2
    pg = maak('pc')
    pg.goto(server.url + '#kaart')
    wacht(pg, 800)
    assert pg.evaluate(namen).count('project') == 4


def test_van_kaart_naar_pagina(maak, server):
    for formaat in ['telefoon', 'pc']:
        pg = maak(formaat)
        pg.goto(server.url + '#kaart')
        wacht(pg, 800)
        assert not pg.is_visible('#k-open')
        if formaat == 'telefoon':
            pg.click('.kbranch >> text=Projecten')
            wacht(pg, 700)
        pg.click('.kproject >> text=Scriptie')
        wacht(pg, 700)
        assert pg.text_content('#k-open').strip() == 'Open Scriptie'
        voor = pg.evaluate('() => ' + ZICHTBAAR + '.length')
        pg.click('#k-open')
        wacht(pg, 300)
        # Op een telefoon in plaats van de kaart, op de pc ernaast. Terug brengt je op dezelfde plek op de kaart.
        assert tekst(pg, '.dtitel') == ['Scriptie'] and pg.is_visible('#vp') == (formaat == 'pc')
        assert pg.text_content('#d-terug-t') == ('Sluiten' if formaat == 'pc' else 'Kaart')
        pg.click('#d-terug')
        wacht(pg, 300)
        assert pg.is_visible('#vp') and not pg.is_visible('#detail')
        assert pg.evaluate('() => ' + ZICHTBAAR + '.length') == voor and pg.is_visible('#k-open')


def overlap(pg):
    return pg.evaluate("""() => {
      const r = """ + ZICHTBAAR + """.map(e => [e.textContent, e.getBoundingClientRect()]);
      const uit = [];
      for (let i = 0; i < r.length; i += 1) for (let j = i + 1; j < r.length; j += 1) {
        const a = r[i][1], b = r[j][1];
        if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) uit.push(r[i][0] + ' / ' + r[j][0]);
      }
      return uit;
    }""")


def test_kaart_alles_open(maak, server):
    for formaat in ['telefoon', 'pc']:
        pg = maak(formaat)
        pg.goto(server.url + '#kaart')
        wacht(pg, 800)
        voor = pg.evaluate('() => ' + ZICHTBAAR + '.length')
        assert not pg.query_selector('#werkstand')
        pg.click('#allesopen')
        wacht(pg, 800)
        assert pg.get_attribute('#allesopen', 'aria-pressed') == 'true'
        # Alles zichtbaar: elk kaartje van de kaart, ook stille projecten en alle notities
        totaal = pg.evaluate("document.querySelectorAll('#origin .n').length")
        assert pg.evaluate('() => ' + ZICHTBAAR + '.length') == totaal, formaat
        assert pg.evaluate("[...document.querySelectorAll('#origin .n[aria-expanded]')].every(e => e.getAttribute('aria-expanded') === 'true')")
        assert overlap(pg) == [], formaat
        # Nog eens tikken: terug zoals het was
        pg.click('#allesopen')
        wacht(pg, 800)
        assert pg.get_attribute('#allesopen', 'aria-pressed') == 'false'
        assert pg.evaluate('() => ' + ZICHTBAAR + '.length') == voor, formaat


def test_kaart_kapt_titels_niet_af(maak, server):
    brein = json.loads(json.dumps(VOORBEELD))
    lang = 'Beslissen welke boeken en welke planken er in de nieuwe kast in de woonkamer komen'
    brein['items'] += [{'id': 'lang-vol', 'tak': 'te-doen', 'titel': lang, 'tekst': 'Met een omschrijving.'},
                       {'id': 'lang-leeg', 'tak': 'te-doen', 'titel': lang},
                       {'id': 'lang-woord', 'tak': 'te-doen', 'titel': 'Hottentottententententoonstellingsterrein'}]
    for formaat in ['telefoon', 'pc']:
        pg = maak(formaat, sleutel=True, github=NepGitHub(brein))
        pg.goto(server.url + '#kaart')
        wacht(pg, 800)
        pg.click('#allesopen')
        wacht(pg, 800)
        assert tekst(pg, '.kl').count(lang) == 2
        # Een lange titel loopt door op een volgende regel en past helemaal in zijn vakje
        assert pg.evaluate("""() => [...document.querySelectorAll('#origin .kl')].filter(e => {
          const t = e.getBoundingClientRect(), v = e.parentElement.getBoundingClientRect();
          return e.scrollWidth > e.clientWidth || getComputedStyle(e).textOverflow === 'ellipsis' ||
            t.left < v.left || t.right > v.right || t.top < v.top || t.bottom > v.bottom;
        }).map(e => e.textContent)""") == [], formaat
        assert overlap(pg) == [], formaat


def test_kaart_opent_met_alles_open(maak, server):
    pg = maak('telefoon', init="localStorage.setItem('brein.voorkeuren', JSON.stringify({ kaartWerk: true }));")
    pg.goto(server.url + '#kaart')
    wacht(pg, 900)
    # Wie de kaart in Werkstand liet openen, krijgt nu alles open
    assert pg.get_attribute('#allesopen', 'aria-pressed') == 'true'
    pg.click('#k-gear')
    wacht(pg, 200)
    assert pg.get_attribute('#v-kalles', 'aria-checked') == 'true'
    assert 'Werkstand' not in pg.text_content('#ipanel')


# Zoeken

def zoek(pg, q):
    pg.fill('#q', q)
    wacht(pg, 300)
    return pg.evaluate("""() => {
      const uit = {}; let groep = '';
      document.querySelectorAll('#l-body .zgroep, #l-body .zr').forEach((e) => {
        if (e.classList.contains('zgroep')) { groep = e.textContent; uit[groep] = []; }
        else uit[groep].push(e.querySelector('.titel').textContent + ' | ' + (e.querySelector('.tekst') ? e.querySelector('.tekst').textContent : ''));
      });
      return uit;
    }""")


def test_zoeken_op_meer_woorden(maak, server):
    pg = maak('telefoon')
    pg.goto(server.url + '#zoek')
    wacht(pg)
    # Eén woord werkt zoals altijd
    assert zoek(pg, 'scriptie') == {'Projecten': ['Scriptie | Feedback verwerken.']}
    assert zoek(pg, 'bronnen') == {'Notities': ['Scriptie, 15 dec | Twee extra bronnen over aandacht gevonden.']}
    # Titel en notitie samen: de notitie
    assert zoek(pg, 'scriptie bronnen') == {'Notities': ['Scriptie, 15 dec | Twee extra bronnen over aandacht gevonden.']}
    # Verspreid over velden en notities: het project
    assert zoek(pg, 'methode bronnen') == {'Projecten': ['Scriptie | De methode staat in concept.']}
    assert zoek(pg, 'wandeling keuzes') == {'Gedachten': ['Helder na wandelen | Na een wandeling denk ik scherper na over lastige keuzes.']}
    # Hoofdletters en volgorde maken niet uit, elk woord wordt gemarkeerd
    assert zoek(pg, 'NAJAAR fotoboek') == {'Projecten': ['Fotoboek 2026 | Het najaar uitkiezen.']}
    assert tekst(pg, '#l-body mark') == ['Fotoboek', 'najaar']
    assert zoek(pg, 'scriptie najaar') == {}
    assert 'Niets gevonden' in pg.text_content('#l-body')


def test_enter_opent_het_eerste_resultaat(maak, server):
    pg = maak('pc')
    pg.goto(server.url + '#zoek')
    wacht(pg)
    pg.fill('#q', 'de')
    pg.press('#q', 'Enter')
    wacht(pg, 300)
    assert tekst(pg, '.dtitel') == tekst(pg, '#l-body .zr .titel')[:1] == ['Scriptie']
    # Op een telefoon verdwijnt bij meer resultaten alleen het toetsenbord; is er één, dan opent het
    pg = maak('telefoon')
    pg.goto(server.url + '#zoek')
    wacht(pg)
    pg.fill('#q', 'de')
    pg.press('#q', 'Enter')
    wacht(pg, 300)
    assert pg.is_visible('#lijst') and pg.evaluate('document.activeElement.id') != 'q'
    pg.fill('#q', 'podcast')
    pg.press('#q', 'Enter')
    wacht(pg, 300)
    assert tekst(pg, '.dtitel') == ['Podcastidee'] and not pg.is_visible('#lijst')
    pg.click('#d-terug')
    wacht(pg, 300)
    assert pg.input_value('#q') == 'podcast'


# Eigen brein, instellingen en de melding bij verversen

def test_eigen_brein_en_instellingen(maak, server):
    gh = NepGitHub()
    pg = maak('telefoon', sleutel=True, github=gh)
    pg.goto(server.url)
    wacht(pg)
    assert gh.aanroepen == 1
    assert tekst(pg, '#l-sub') == ['Bijgewerkt 17 december 2026']
    pg.click('#b-gear')
    wacht(pg, 200)
    assert pg.text_content('#v-opgehaald').startswith('vandaag ')
    assert pg.text_content('#v-inhoud') == '17 december 2026'
    assert pg.text_content('#v-versie') == VERSIE
    assert pg.text_content('#v-appsinds').startswith('Op dit apparaat sinds vandaag ')
    assert pg.get_attribute('#v-opgehaald', 'class') == 'iwaarde'
    pg.click('#v-tekst button[data-w="groot"]')
    pg.reload()
    wacht(pg)
    assert json.loads(pg.evaluate("localStorage.getItem('brein.voorkeuren')"))['tekst'] == 'groot'


def test_melding_bij_verlopen_sleutel(maak, server):
    gh = NepGitHub()
    pg = maak('telefoon', sleutel=True, github=gh, netwerkfouten=True)
    pg.goto(server.url)
    wacht(pg)
    assert not pg.query_selector('#l-sub .oud')
    gh.modus = '401'
    pg.reload()
    wacht(pg)
    # Bij een verlopen sleutel verschijnt de melding meteen
    assert pg.text_content('#l-sub .oud').startswith('Niet ververst sinds ')
    pg.click('#l-sub .oud')
    wacht(pg, 200)
    assert pg.is_visible('#sheet')
    assert 'verlopen' in pg.text_content('#f-msg')
    # Sleutel weer goed: Nu verversen haalt de melding weg
    gh.modus = 'ok'
    pg.click('#b-ververs')
    wacht(pg)
    assert pg.text_content('#f-msg') == 'Bijgewerkt.'
    assert not pg.query_selector('#l-sub .oud')


def test_korte_storing_eerst_zonder_melding(maak, server):
    gh = NepGitHub()
    pg = maak('telefoon', sleutel=True, github=gh, netwerkfouten=True)
    pg.goto(server.url)
    wacht(pg)
    gh.modus = 'offline'
    pg.reload()
    wacht(pg)
    assert not pg.query_selector('#l-sub .oud')
    # Na meer dan vijf minuten zonder verversen komt de melding wel
    pg.evaluate("(() => { const c = JSON.parse(localStorage.getItem('brein.cache')); c.t = Date.now() - 3 * 3600000; localStorage.setItem('brein.cache', JSON.stringify(c)); })()")
    pg.reload()
    wacht(pg)
    assert pg.text_content('#l-sub .oud').startswith('Niet ververst sinds ')
    assert tekst(pg, '.pk .titel') == ['Scriptie', 'Fotoboek 2026']


# Offline openen en nieuwe versies

def test_opent_zonder_internet(maak):
    eigen = Server()
    try:
        gh = NepGitHub()
        pg = maak('telefoon', sleutel=True, github=gh, service_worker=True, netwerkfouten=True)
        pg.goto(eigen.url)
        wacht(pg, 800)
        pg.evaluate('navigator.serviceWorker.ready.then(() => true)')
        wacht(pg, 800)
        assert pg.evaluate('!!navigator.serviceWorker.controller')
        eigen.stop()
        gh.modus = 'offline'
        pg.reload()
        wacht(pg, 1200)
        assert pg.title() == 'Brein'
        assert tekst(pg, '.pk .titel') == ['Scriptie', 'Fotoboek 2026']
        assert pg.evaluate('document.fonts.check(\'700 32px "Space Grotesk"\')')
        # Zoek nu zegt zonder internet eerlijk dat het niet lukt
        pg.click('#b-gear')
        pg.click('#b-update')
        wacht(pg, 800)
        assert pg.text_content('#s-update') == 'Zoeken lukte niet. Heb je internet?'
    finally:
        eigen.stop()


def test_service_worker_laat_nieuwe_versie_door(maak, tmp_path):
    from conftest import APP
    kopie = tmp_path / 'app'
    shutil.copytree(APP, kopie, ignore=shutil.ignore_patterns('.git', 'tests', '.github'))
    eigen = Server(kopie)
    try:
        pg = maak('telefoon', service_worker=True)
        pg.goto(eigen.url)
        wacht(pg, 800)
        pg.evaluate('navigator.serviceWorker.ready.then(() => true)')
        wacht(pg, 800)
        assert pg.evaluate('!!navigator.serviceWorker.controller')
        # Een nieuwe versie op de server: de service worker vraagt de pagina eerst aan het net
        (kopie / 'index.html').write_text(HTML.replace("const VERSIE = '" + VERSIE + "'", "const VERSIE = '2099.1.1'"), encoding='utf-8')
        gevonden = pg.evaluate("fetch(location.pathname, { cache: 'no-cache' }).then(r => r.text()).then(t => /const VERSIE = '([0-9.]+)'/.exec(t)[1])")
        assert gevonden == '2099.1.1'
        pg.reload()
        wacht(pg, 800)
        assert pg.evaluate("[...document.scripts].map(s => s.textContent).join('').indexOf(\"const VERSIE = '2099.1.1'\") >= 0")
    finally:
        eigen.stop()


def test_nieuwe_versie_laadt_vanzelf(maak, server):
    pg = maak('pc', init="sessionStorage.setItem('laadteller', String((+sessionStorage.getItem('laadteller') || 0) + 1));")
    staat = {'nieuw': False}
    nieuw = HTML.replace("const VERSIE = '" + VERSIE + "'", "const VERSIE = '2099.1.1'").replace('<title>Brein</title>', '<title>Brein nieuw</title>')

    def pagina(route):
        if staat['nieuw']:
            route.fulfill(status=200, content_type='text/html; charset=utf-8', body=nieuw)
        else:
            route.continue_()
    pg.route(server.url, pagina)
    pg.clock.install()
    pg.goto(server.url)
    pg.clock.run_for(2000)
    staat['nieuw'] = True
    for _ in range(4):
        pg.clock.run_for(11000)
        wacht(pg, 400)
    pg.clock.run_for(1000)
    wacht(pg, 400)
    assert pg.title() == 'Brein nieuw'
    # Geen herlaadlus: daarna blijft de teller staan
    pg.clock.run_for(700000)
    wacht(pg, 400)
    assert pg.evaluate("sessionStorage.getItem('laadteller')") == '2'


# Beveiliging

def test_alleen_eigen_site_en_github(maak, server):
    gh = NepGitHub()
    pg = maak('pc', sleutel=True, github=gh)
    hosts = set()
    pg.on('request', lambda r: hosts.add(r.url.split('/')[2]))
    pg.goto(server.url)
    for v in ['#ideeen', '#stroom', '#kaart', '#zoek']:
        pg.goto(server.url + v)
        wacht(pg, 300)
    assert hosts == {'127.0.0.1:' + str(server.poort), 'api.github.com'}


def test_beveiligingsregel_blokkeert_andere_sites(maak, server):
    pg = maak('telefoon', netwerkfouten=True, negeer=('CSP ', 'Refused to', 'Content Security Policy'))
    meldingen = []
    pg.on('console', lambda m: meldingen.append(m.text) if m.text.startswith('CSP ') else None)
    pg.goto(server.url)
    wacht(pg)
    pg.evaluate("fetch('https://example.org/sleutel').catch(() => {}); const i = new Image(); i.src = 'https://example.org/p.png'; document.body.append(i);")
    wacht(pg, 500)
    assert any(m.startswith('CSP connect-src') for m in meldingen), meldingen
    assert any(m.startswith('CSP img-src') for m in meldingen), meldingen


def test_knop_zoek_nu(maak, server):
    pg = maak('telefoon', init="sessionStorage.setItem('laadteller', String((+sessionStorage.getItem('laadteller') || 0) + 1));", netwerkfouten=True)
    staat = {'modus': 'zelfde'}
    nieuw = HTML.replace("const VERSIE = '" + VERSIE + "'", "const VERSIE = '2099.1.1'").replace('<title>Brein</title>', '<title>Brein nieuw</title>')

    def pagina(route):
        if staat['modus'] == 'nieuw':
            route.fulfill(status=200, content_type='text/html; charset=utf-8', body=nieuw)
        elif staat['modus'] == 'offline' and route.request.resource_type == 'fetch':
            route.abort('internetdisconnected')
        else:
            route.continue_()
    pg.route(server.url, pagina)
    pg.goto(server.url)
    wacht(pg)
    pg.click('#b-gear')
    wacht(pg, 200)
    assert pg.text_content('#s-update') == 'De app zoekt ook zelf, elke tien minuten'
    # Zelfde versie
    pg.click('#b-update')
    wacht(pg, 500)
    assert pg.text_content('#s-update') == 'Je hebt de nieuwste versie.'
    # Geen verbinding
    staat['modus'] = 'offline'
    pg.click('#b-update')
    wacht(pg, 500)
    assert pg.text_content('#s-update') == 'Zoeken lukte niet. Heb je internet?'
    assert pg.text_content('#b-update') == 'Zoek nu'
    # Nieuwe versie: de app laadt opnieuw en meldt dat hij is bijgewerkt
    staat['modus'] = 'nieuw'
    pg.click('#b-update')
    wacht(pg, 300)
    assert pg.text_content('#s-update') == 'Versie 2099.1.1 gevonden. De app laadt opnieuw.'
    for _ in range(50):
        if pg.title() == 'Brein nieuw':
            break
        wacht(pg, 100)
    assert pg.title() == 'Brein nieuw'
    wacht(pg, 700)
    assert pg.text_content('#toast') == 'De app is bijgewerkt.'
    assert pg.evaluate("sessionStorage.getItem('laadteller')") == '2'


# Aan de beurt

BEURT = {
    'schema': 'brein/1', 'titel': 'Test', 'bijgewerkt': '2026-12-20',
    'takken': VOORBEELD['takken'],
    'items': [
        {'id': 'groot', 'tak': 'te-doen', 'titel': 'Grote klus', 'sinds': '2026-12-01', 'matrix': 'inplannen', 'moeite': 'groot'},
        {'id': 'haast', 'tak': 'te-doen', 'titel': 'Haast', 'sinds': '2026-12-02', 'matrix': 'later', 'moeite': 'klein', 'deadline': '2026-12-28'},
        {'id': 'nu', 'tak': 'te-doen', 'titel': 'Nu doen', 'sinds': '2026-12-03', 'matrix': 'nu-doen', 'moeite': 'middel'},
        {'id': 'klein', 'tak': 'te-doen', 'titel': 'Kleine klus', 'sinds': '2026-12-04', 'matrix': 'afhandelen', 'moeite': 'klein'},
        {'id': 'wacht', 'tak': 'te-doen', 'titel': 'Later terug', 'sinds': '2026-12-04', 'matrix': 'nu-doen', 'moeite': 'klein', 'herinner': '2027-01-05'},
        {'id': 'af', 'tak': 'te-doen', 'titel': 'Al gedaan', 'sinds': '2026-12-05', 'matrix': 'nu-doen', 'status': 'klaar', 'deadline': '2026-12-20'},
        {'id': 'gedachte', 'tak': 'gedachten', 'titel': 'Terugzien', 'sinds': '2026-12-01', 'tekst': 'Iets om over na te denken.', 'herinner': '2026-12-24'},
        {'id': 'oud', 'tak': 'ideeen', 'titel': 'Oud idee', 'sinds': '2026-11-01', 'tekst': 'Een idee.'},
        {'id': 'project', 'tak': 'projecten', 'titel': 'Project', 'sinds': '2026-11-01', 'notities': [{'datum': '2026-11-02', 'tekst': 'Een vergeten notitie.'}]},
    ],
    'overzicht': {'datum': '2026-12-20', 'terug': [{'id': 'oud'}, {'id': 'project', 'notitie': 'Een vergeten notitie.'}, {'id': 'project', 'notitie': 'Bestaat niet meer.'}, {'id': 'weg'}]},
}


def kopie(data=BEURT):
    return json.loads(json.dumps(data))


def open_op(maak, server, dag, data=BEURT, formaat='telefoon', **k):
    pg = maak(formaat, sleutel=True, github=NepGitHub(data), **k)
    pg.clock.set_fixed_time(datetime.fromisoformat(dag + 'T10:00:00'))
    pg.goto(server.url + '#nu')
    wacht(pg)
    return pg


def test_aan_de_beurt(maak, server):
    pg = open_op(maak, server, '2026-12-25')
    # Eerst de herinnering, dan wat dringt, dan aanvullen tot 4 punten; de grote klus past er niet meer bij
    assert tekst(pg, '#l-body .titel') == ['Terugzien', 'Nu doen', 'Haast', 'Kleine klus', 'Oud idee', 'Een vergeten notitie.']
    assert tekst(pg, '#l-body .tsub') == ['Nu doen, tot een paar uur', 'Nog 3 dagen, later, hooguit half uur', 'Snel afhandelen, hooguit half uur']
    assert 'Dit past in deze week. Nog 2 staan bij Alle taken.' in pg.text_content('#l-body')
    # Een taak is één rij van dezelfde hoogte
    assert pg.eval_on_selector_all('.taak', 'r => r.map(e => Math.round(e.getBoundingClientRect().height))') == [67, 67, 67]
    pg.click('#l-rij .chip[data-w="alles"]')
    assert tekst(pg, '#l-body .zgroep') == ['Nu doen', 'Inplannen', 'Snel afhandelen', 'Later']
    assert 'Komt terug op 5 jan' in pg.text_content('#l-body')
    pg.click('#l-rij .chip[data-w="klaar"]')
    assert tekst(pg, '#l-body .titel') == ['Al gedaan'] and tekst(pg, '#l-body .tsub') == ['Klaar']


def test_aan_de_beurt_op_andere_dagen(maak, server):
    # Voor de deadline, te laat, en als herinnering en overzicht voorbij zijn
    pg = open_op(maak, server, '2026-12-18')
    assert 'Terugzien' not in tekst(pg, '#l-body .titel') and 'Een vergeten notitie.' not in tekst(pg, '#l-body .titel')
    pg = open_op(maak, server, '2026-12-29')
    assert '1 dag te laat' in tekst(pg, '#l-body .tsub b')
    assert 'Weer even bekijken' not in pg.text_content('#l-body')
    pg = open_op(maak, server, '2027-01-05')
    assert 'Herinnering van 5 jan, nu doen, hooguit half uur' in tekst(pg, '#l-body .tsub') and 'Terugzien' not in tekst(pg, '#l-body .titel')


def test_aan_de_beurt_nieuwe_dag(maak, server):
    pg = open_op(maak, server, '2026-12-27')
    assert 'Morgen de laatste dag' in tekst(pg, '#l-body .tsub b')
    pg.clock.set_fixed_time(datetime.fromisoformat('2026-12-28T00:05:00'))
    pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    wacht(pg, 300)
    assert 'Vandaag de laatste dag' in tekst(pg, '#l-body .tsub b')


def test_getal_verdwijnt_na_kijken(maak, server):
    data = json.loads(json.dumps(BEURT))
    pg = maak('telefoon', sleutel=True, github=NepGitHub(data))
    getal = lambda: tekst(pg, '#tabs .tbadge')

    def kijk(dag, waar):
        pg.clock.set_fixed_time(datetime.fromisoformat(dag + 'T10:00:00'))
        pg.goto(server.url + '#' + waar)
        pg.reload()
        wacht(pg, 400)
    kijk('2026-12-25', 'projecten')
    assert getal() == ['3']
    # Tabblad geopend: getal weg, ook daarna en na opnieuw openen van de app
    pg.click('#tabs a[href="#nu"]')
    wacht(pg, 200)
    assert getal() == []
    pg.click('#tabs a[href="#projecten"]')
    wacht(pg, 200)
    assert getal() == []
    kijk('2026-12-26', 'projecten')
    assert getal() == []
    # De laatste dag komt eraan, en er komt iets nieuws bij dat dringt
    kijk('2026-12-27', 'projecten')
    assert getal() == ['1']
    data['items'].append({'id': 'extra', 'tak': 'te-doen', 'titel': 'Nieuw', 'sinds': '2026-12-27', 'matrix': 'nu-doen', 'moeite': 'klein'})
    kijk('2026-12-27', 'projecten')
    assert getal() == ['2']


def test_niets_aan_de_beurt(maak, server):
    pg = open_op(maak, server, '2026-12-25', dict(BEURT, items=[], overzicht=None))
    assert tekst(pg, '#l-body') == ['Niets aan de beurt.']
    assert not pg.query_selector('#tabs .tbadge')


def test_taak_is_geen_project(maak, server):
    pg = open_op(maak, server, '2026-12-25')
    pg.goto(server.url + '#projecten')
    wacht(pg, 300)
    pg.click('#l-rij .chip[data-w="alles"]')
    assert tekst(pg, '.pk .titel') == ['Project']
    # De taak zelf toont zijn uiterste datum
    pg.goto(server.url + '#nu/haast')
    wacht(pg, 300)
    assert tekst(pg, '.dmeta .pil') == ['Nog te doen', 'Nog 3 dagen', 'Later', 'Klein']
    assert pg.text_content('.ddata') == 'Uiterlijk 28 december 2026'
    assert pg.text_content('#d-terug-t') == 'Aan de beurt'


def test_tabbladen_passen_op_een_kleine_telefoon(maak, server):
    pg = maak('telefoon')
    pg.set_viewport_size({'width': 320, 'height': 600})
    pg.goto(server.url)
    wacht(pg)
    assert pg.evaluate("[...document.querySelectorAll('#tabs a')].every(a => a.lastElementChild.getBoundingClientRect().width <= a.clientWidth)")


# Meldingen. De pushdienst zelf is er in een test niet, dus het abonnement is nagebootst.

NEP_PUSH = """(() => {
  let sub = null;
  const maak = (o) => ({ sleutel: o.applicationServerKey, unsubscribe: () => { sub = null; return Promise.resolve(true); },
    toJSON: () => ({ endpoint: 'https://push.example/abc', keys: { p256dh: 'P', auth: 'A' } }) });
  Notification.requestPermission = () => { window.gevraagd = navigator.userActivation.isActive; return Promise.resolve('granted'); };
  Object.defineProperty(Notification, 'permission', { get: () => 'granted' });
  PushManager.prototype.subscribe = (o) => { window.opties = o; sub = maak(o); return Promise.resolve(sub); };
  PushManager.prototype.getSubscription = () => Promise.resolve(sub);
  window.verlies = () => { sub = null; };
  Object.defineProperty(navigator, 'clipboard', { value: { writeText: (t) => { window.klembord = t; return Promise.resolve(); } } });
})();"""


def test_meldingen_aanzetten(maak, server):
    pg = maak('telefoon', sleutel=True, github=NepGitHub(BEURT), service_worker=True, init=NEP_PUSH)
    pg.goto(server.url + '#nu')
    wacht(pg)
    pg.click('#b-gear')
    assert pg.text_content('#b-meld') == 'Aanzetten'
    pg.click('#b-meld')
    wacht(pg)
    assert pg.evaluate('window.gevraagd') and pg.evaluate('window.opties.userVisibleOnly')
    assert pg.is_visible('#r-meld') and pg.text_content('#s-meld') == 'Bijna klaar: zet de code op GitHub'
    assert pg.get_attribute('#a-meld', 'href') == 'https://github.com/login?return_to=https%3A%2F%2Fgithub.com%2Fvoorbeeld%2FBrein-data%2Fsettings%2Fsecrets%2Factions%2Fnew'
    pg.click('#b-meldkopie')
    code = pg.evaluate('window.klembord')
    assert code.startswith('brein1.')
    ruw = code[7:]
    inhoud = json.loads(base64.urlsafe_b64decode(ruw + '=' * (-len(ruw) % 4)))
    assert {k: inhoud[k] for k in 'epau'} == {'e': 'https://push.example/abc', 'p': 'P', 'a': 'A', 'u': server.url}
    # De privésleutel in de code hoort bij de openbare sleutel van het abonnement
    assert len(base64.urlsafe_b64decode(inhoud['k'] + '=')) == 32
    assert pg.evaluate('window.opties.applicationServerKey.length') == 65
    # De code blijft nergens op het apparaat staan
    assert inhoud['k'] not in pg.evaluate('JSON.stringify(localStorage) + JSON.stringify(sessionStorage)')
    # Raakt het abonnement kwijt, dan zegt de app dat
    pg.click('#i-sluit')
    pg.evaluate("window.verlies(); document.dispatchEvent(new Event('visibilitychange'))")
    wacht(pg, 300)
    assert 'Meldingen staan niet meer aan' in pg.text_content('#meldweg')
    pg.click('#meldweg')
    pg.click('#b-meld')
    wacht(pg)
    assert not pg.query_selector('#meldweg')
    pg.click('#b-meld')
    wacht(pg, 300)
    assert pg.text_content('#b-meld') == 'Aanzetten' and not pg.is_visible('#r-meld')


def test_melding_komt_binnen(maak, server):
    pg = maak('telefoon', sleutel=True, github=NepGitHub(BEURT), service_worker=True)
    pg.goto(server.url)
    pg.evaluate('navigator.serviceWorker.ready.then(() => true)')
    wacht(pg)
    # De testbrowser op GitHub kan zelf geen meldingen tonen. Onthoud daarom wat de app wil laten zien.
    sw = pg.context.service_workers[0]
    sw.evaluate("""() => {
      self.getoond = [];
      ServiceWorkerRegistration.prototype.showNotification = (titel, o) => { self.getoond.push([titel, o.body, o.data.url]); return Promise.resolve(); };
    }""")
    cdp = pg.context.new_cdp_session(pg)
    reg = []
    cdp.on('ServiceWorker.workerRegistrationUpdated', lambda e: reg.extend(e['registrations']))
    cdp.send('ServiceWorker.enable')
    wacht(pg, 300)

    def stuur(data):
        cdp.send('ServiceWorker.deliverPushMessage', {'origin': server.url.rstrip('/'), 'registrationId': reg[-1]['registrationId'], 'data': data})
        wacht(pg, 500)
        return sw.evaluate('self.getoond')
    url = server.url + '#nu/haast'
    assert stuur(json.dumps({'web_push': 8030, 'notification': {'title': 'Aan de beurt', 'body': 'Haast: nog 3 dagen', 'navigate': url}})) == [['Aan de beurt', 'Haast: nog 3 dagen', url]]
    # Ook een onleesbaar bericht geeft een melding, anders raakt het abonnement kwijt
    assert ['Brein', 'Er is iets aan de beurt.', ''] in stuur('geen json')
    assert int(pg.evaluate("caches.match('laatste-melding').then(r => r.text())")) > 0


def test_tik_op_melding_opent_de_goede_plek(maak, server):
    pg = maak('telefoon', sleutel=True, github=NepGitHub(BEURT), service_worker=True)
    pg.goto(server.url + '#kaart')
    pg.evaluate('navigator.serviceWorker.ready.then(() => true)')
    wacht(pg)
    sw = pg.context.service_workers[0]
    tik = """(url) => new Promise((klaar) => {
      const e = new Event('notificationclick');
      e.notification = { close() {}, data: { url: url } };
      e.waitUntil = (p) => p.catch(() => {}).then(klaar);
      self.dispatchEvent(e);
    })"""
    sw.evaluate(tik, server.url + '#nu/haast')
    wacht(pg, 300)
    assert pg.evaluate('location.hash') == '#nu/haast' and tekst(pg, '.dtitel') == ['Haast']
    # Een vreemd adres telt niet
    sw.evaluate(tik, 'https://example.org/#kwaad')
    wacht(pg, 300)
    assert pg.evaluate('location.hash') == '#nu' and pg.url.startswith(server.url)


# Voltooien en invoeren vanuit de app

def eigen(maak, server, waar, gh, formaat='telefoon', dag='2026-12-25', **k):
    pg = maak(formaat, sleutel=True, github=gh, **k)
    pg.clock.set_fixed_time(datetime.fromisoformat(dag + 'T10:00:00'))
    pg.goto(server.url + '#' + waar)
    wacht(pg)
    return pg


def naar(pg, dag, tijd='08:00'):
    """Een andere dag, terwijl de app open bleef staan."""
    pg.clock.set_fixed_time(datetime.fromisoformat(dag + 'T' + tijd + ':00'))
    pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    wacht(pg, 400)


def item(gh, id):
    return next(i for i in gh.data['items'] if i['id'] == id)


def rij(pg):
    return json.loads(pg.evaluate("localStorage.getItem('brein.wachtrij')") or '[]')


def typ(pg, tekst_):
    pg.fill('#n-tekst', tekst_)
    pg.click('#n-bewaar')
    wacht(pg, 400)


def test_klaar_op_de_kaart_en_ongedaan(maak, server):
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'nu', gh)
    voor = tekst(pg, '#l-body .titel')
    pg.click('[data-klaar="haast"]')
    wacht(pg, 400)
    # Alleen dit item en de datum veranderen
    verwacht = kopie()
    next(i for i in verwacht['items'] if i['id'] == 'haast').update(status='klaar', klaarop='2026-12-25')
    verwacht['bijgewerkt'] = '2026-12-25'
    assert gh.data == verwacht
    assert [m for m, _ in gh.geschreven] == ['Klaar: Haast (vanuit de app)']
    # De taak blijft op zijn plek staan, met een gevuld rondje, en de rest van de lijst verspringt niet
    assert tekst(pg, '#l-body .titel') == voor and rij(pg) == []
    assert pg.get_attribute('[data-klaar="haast"]', 'aria-pressed') == 'true'
    pg.click('#toast button')
    wacht(pg, 400)
    assert item(gh, 'haast') == item(NepGitHub(BEURT), 'haast') and tekst(pg, '#l-body .titel') == voor
    assert pg.get_attribute('[data-klaar="haast"]', 'aria-pressed') == 'false'
    # In de lijst Klaar zet het rondje een taak weer open
    pg.click('#l-rij .chip[data-w="klaar"]')
    assert pg.get_attribute('[data-klaar="af"]', 'aria-pressed') == 'true'
    pg.click('[data-klaar="af"]')
    wacht(pg, 400)
    assert 'status' not in item(gh, 'af')


def test_afgevinkt_blijft_tot_morgen_staan(maak, server):
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'nu', gh)
    # Ook als alles wat klaar is verborgen wordt
    pg.click('#b-gear')
    pg.click('#v-verberg')
    pg.press('#ipanel', 'Escape')
    wacht(pg, 200)
    pg.click('[data-klaar="haast"]')
    wacht(pg, 400)
    assert item(gh, 'haast')['status'] == 'klaar'
    # Na opnieuw openen, bij Alle taken en zonder de knop onderin zet je hem op dezelfde plek terug
    pg.reload()
    wacht(pg)
    assert 'Tik nog eens om terug te zetten' in pg.text_content('#l-body') and 'Al gedaan' not in pg.text_content('#l-body')
    pg.click('#l-rij .chip[data-w="alles"]')
    assert pg.get_attribute('[data-klaar="haast"]', 'aria-pressed') == 'true'
    pg.click('[data-klaar="haast"]')
    wacht(pg, 400)
    assert 'status' not in item(gh, 'haast') and pg.get_attribute('[data-klaar="haast"]', 'aria-pressed') == 'false'
    # Het toetsenbord blijft op dezelfde knop staan
    assert pg.evaluate("document.activeElement.getAttribute('data-klaar')") == 'haast'
    pg.click('[data-klaar="haast"]')
    wacht(pg, 400)
    # Op een ander apparaat staat hij er ook nog
    pg2 = eigen(maak, server, 'nu', gh, formaat='ipad')
    assert pg2.get_attribute('[data-klaar="haast"]', 'aria-pressed') == 'true'
    # De volgende dag is hij weg
    naar(pg, '2026-12-26')
    assert item(gh, 'haast')['status'] == 'klaar' and 'Haast' not in tekst(pg, '#l-body .titel')


def test_week_is_af_te_krijgen(maak, server):
    data = kopie()
    data['items'] = [i for i in data['items'] if i['tak'] == 'te-doen']
    data['overzicht'] = None
    gh = NepGitHub(data)
    titels = lambda: tekst(pg, '#l-body .titel')
    pg = eigen(maak, server, 'nu', gh, dag='2026-12-22')
    assert titels() == ['Nu doen', 'Haast', 'Kleine klus']
    pg.click('[data-klaar="nu"]')
    wacht(pg, 400)
    # De dag erna schuift er niets nieuws aan: wat klaar is, houdt zijn punten
    naar(pg, '2026-12-23')
    assert titels() == ['Haast', 'Kleine klus'] and item(gh, 'nu')['klaarop'] == '2026-12-22'
    pg.click('[data-klaar="haast"]')
    pg.click('[data-klaar="klein"]')
    wacht(pg, 600)
    naar(pg, '2026-12-24')
    assert titels() == [] and 'Klaar voor deze week. Nog 2 staan bij Alle taken.' in pg.text_content('#l-body')
    # Iets extra's uit Alle taken verandert de week niet, en wat dringt komt er altijd bij
    gh.data['items'].append({'id': 'spoed', 'tak': 'te-doen', 'titel': 'Spoed', 'sinds': '2026-12-24', 'matrix': 'nu-doen', 'moeite': 'groot'})
    pg.reload()
    wacht(pg)
    assert titels() == ['Spoed']
    # Zondagavond, met het overzicht van de nieuwe week, begint de telling opnieuw. Zonder overzicht op maandag.
    naar(pg, '2026-12-27')
    assert titels() == ['Spoed']
    gh.data['items'].pop()
    gh.data['overzicht'] = {'datum': '2026-12-27', 'terug': []}
    pg.reload()
    wacht(pg)
    assert titels() == ['Grote klus']
    gh.data['overzicht'] = None
    pg.reload()
    wacht(pg)
    assert titels() == []
    naar(pg, '2026-12-28')
    assert titels() == ['Grote klus']


def test_oude_wachtrij_gaat_mee(maak, server):
    # Een tik op Klaar uit versie 2026.12.22.4 of .5 die nog niet verstuurd was, met het tijdstip in het nummer
    ms, nr = int(datetime.fromisoformat('2026-12-23T12:00:00').timestamp() * 1000), ''
    while ms:
        ms, rest = divmod(ms, 36)
        nr = '0123456789abcdefghijklmnopqrstuvwxyz'[rest] + nr
    oud = [{'op': 'status', 'id': 'haast', 'status': 'klaar', 'titel': 'Haast', 'nr': nr + '-a4f9k2', 'van': 'voorbeeld/brein-data/brein.json'}]
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'nu', gh, init="if (!sessionStorage.x) { sessionStorage.x = 1; localStorage.setItem('brein.wachtrij', " + json.dumps(json.dumps(oud)) + "); }")
    assert item(gh, 'haast')['status'] == 'klaar' and item(gh, 'haast')['klaarop'] == '2026-12-23' and rij(pg) == []
    assert [m for m, _ in gh.geschreven] == ['Klaar: Haast (vanuit de app)']


# Weer even bekijken: elke dag één gedachte of idee terug

TERUG = {
    'schema': 'brein/1', 'titel': 'Test', 'bijgewerkt': '2026-12-20', 'takken': VOORBEELD['takken'],
    'items': [
        {'id': 'vast', 'tak': 'ideeen', 'titel': 'Vastgezet', 'sinds': '2026-11-01', 'vast': True},
        {'id': 'eerste', 'tak': 'ideeen', 'titel': 'Eerste', 'sinds': '2026-12-01', 'tekst': 'Een idee.', 'notities': [{'datum': '2026-12-02', 'tekst': 'Erbij.'}]},
        {'id': 'tweede', 'tak': 'gedachten', 'titel': 'Tweede', 'sinds': '2026-12-05'},
        {'id': 'derde', 'tak': 'ideeen', 'titel': 'Derde', 'sinds': '2026-12-22', 'notities': [{'datum': '2026-12-23', 'tekst': 'Alleen een notitie.'}]},
        {'id': 'project', 'tak': 'projecten', 'titel': 'Project', 'sinds': '2026-11-01'},
    ],
}
kaartje = lambda pg: tekst(pg, '.bekijk .titel')


def kies(pg, keus):
    pg.click('[data-antwoord="' + keus + '"]')
    wacht(pg, 400)


def test_elke_dag_een_gedachte(maak, server):
    gh = NepGitHub(kopie(TERUG))
    pg = eigen(maak, server, 'nu', gh)
    # Wat je het langst niet zag komt eerst. Vastgezette ideeën, projecten en wat jonger is dan vijf dagen niet.
    assert kaartje(pg) == ['Eerste'] and tekst(pg, '.bekijk .kopje') == ['Idee, 1 dec'] and tekst(pg, '.keuzes button') == ['Houden', 'Later', 'Taak', 'Weg']
    # Geen getal bij het tabblad, en zonder antwoord blijft hetzelfde kaartje staan
    assert tekst(pg, '#tabs .tbadge') == []
    naar(pg, '2026-12-27')
    assert kaartje(pg) == ['Eerste']
    kies(pg, 'houden')
    assert item(gh, 'eerste') == {**TERUG['items'][1], 'gezien': '2026-12-27', 'rust': 56} and gh.geschreven[-1][0] == 'Houden: Eerste (vanuit de app)'
    # Nieuwe velden komen voor de notities, zodat het bestand leesbaar blijft
    assert list(item(gh, 'eerste')) == ['id', 'tak', 'titel', 'sinds', 'tekst', 'gezien', 'rust', 'notities']
    assert 'Komt over 8 weken terug' in pg.text_content('#toast') and kaartje(pg) == [] and 'Morgen een andere.' in pg.text_content('#l-body')
    naar(pg, '2026-12-28')
    assert kaartje(pg) == ['Tweede']
    kies(pg, 'weg')
    assert item(gh, 'tweede') == {**TERUG['items'][2], 'status': 'klaar', 'klaarop': '2026-12-28', 'gezien': '2026-12-28'}
    naar(pg, '2026-12-29')
    assert kaartje(pg) == ['Derde'] and tekst(pg, '.bekijk .tekst') == ['Alleen een notitie.']
    kies(pg, 'taak')
    assert item(gh, 'derde')['tak'] == 'te-doen' and 'Dit was voorlopig de laatste.' in pg.text_content('#l-body')
    assert tekst(pg, '.taak .titel') == ['Derde'] and tekst(pg, '.tsub') == ['Nog geen plek']
    # Wat je wegdeed staat bij Klaar, en is terug te zetten
    pg.click('#l-rij .chip[data-w="klaar"]')
    assert tekst(pg, '#l-body .titel') == ['Tweede'] and tekst(pg, '.tsub') == ['Gedachte, klaar op 28 dec']
    pg.click('[data-klaar="tweede"]')
    wacht(pg, 400)
    assert 'status' not in item(gh, 'tweede') and 'klaarop' not in item(gh, 'tweede')
    # Na acht weken rust komt het eerste idee terug; met elke Houden duurt dat langer, tot een half jaar
    pg.click('#l-rij .chip[data-w="nu"]')
    item(gh, 'tweede')['status'] = 'klaar'
    for dag, terug, rust in [('2027-02-20', '2027-02-21', 112), ('2027-06-12', '2027-06-13', 182), ('2027-12-11', '2027-12-12', 182)]:
        naar(pg, dag)
        pg.reload()
        wacht(pg)
        assert kaartje(pg) == [], dag
        naar(pg, terug)
        assert kaartje(pg) == ['Eerste'], terug
        kies(pg, 'houden')
        assert item(gh, 'eerste')['rust'] == rust


def test_net_opgeschreven_komt_niet_terug(maak, server):
    data = kopie(TERUG)
    data['items'] = [i for i in data['items'] if i['id'] == 'derde']
    pg = eigen(maak, server, 'nu', NepGitHub(data), dag='2026-12-27')
    # Pas vijf dagen nadat je er voor het laatst iets bij schreef
    assert 'Niets aan de beurt.' in pg.text_content('#l-body')
    naar(pg, '2026-12-28')
    assert kaartje(pg) == ['Derde']


def test_kaartje_en_week_met_verbergen(maak, server):
    data = kopie(TERUG)
    data['items'] += [{'id': 'groot', 'tak': 'te-doen', 'titel': 'Grote klus', 'sinds': '2026-12-01', 'matrix': 'inplannen', 'moeite': 'groot'},
                      {'id': 'klein', 'tak': 'te-doen', 'titel': 'Kleine klus', 'sinds': '2026-12-02', 'matrix': 'inplannen', 'moeite': 'klein'}]
    gh = NepGitHub(data)
    pg = eigen(maak, server, 'nu', gh, dag='2026-12-22', init="localStorage.setItem('brein.voorkeuren', JSON.stringify({ verberg: true }));")
    # Met Stil en klaar verbergen aan telt mee wat je wegdeed of afvinkte, ook als je het niet meer ziet
    kies(pg, 'weg')
    pg.click('[data-klaar="groot"]')
    wacht(pg, 400)
    assert kaartje(pg) == [] and 'Morgen een andere.' in pg.text_content('#l-body')
    naar(pg, '2026-12-23')
    assert tekst(pg, '#l-body .titel') == ['Tweede'] and 'Klaar voor deze week. Nog 1 staat bij Alle taken.' in pg.text_content('#l-body')


def test_antwoord_ongedaan_maken(maak, server):
    gh = NepGitHub(kopie(TERUG))
    pg = eigen(maak, server, 'nu', gh)
    for keus in ['houden', 'taak', 'weg']:
        kies(pg, keus)
        assert gh.data['items'] != TERUG['items']
        pg.click('#toast button')
        wacht(pg, 400)
        # Alles staat weer precies zoals het was
        assert gh.data['items'] == TERUG['items'] and kaartje(pg) == ['Eerste'], keus


def test_later_terugzien(maak, server):
    gh = NepGitHub(kopie(TERUG))
    pg = eigen(maak, server, 'nu', gh, dag='2026-12-23')
    opties = lambda: pg.eval_on_selector_all('.optie', 'l => l.map(e => [e.firstChild.textContent, e.lastChild.textContent])')
    kies(pg, 'later')
    assert pg.text_content('#t-wat') == 'Eerste'
    assert opties() == [['Morgen', 'do 24 dec'], ['Dit weekend', 'za 26 dec'], ['Volgende week', 'ma 28 dec'], ['Volgende maand', 'za 23 jan']]
    pg.keyboard.press('Escape')
    assert not pg.is_visible('#tsheet') and gh.geschreven == []
    # Op vrijdag en zondag staat morgen er maar één keer bij; de 31e wordt de laatste dag van een korte maand
    for dag, verwacht in [('2026-12-25', [['Morgen', 'za 26 dec'], ['Volgende week', 'ma 28 dec'], ['Volgend weekend', 'za 2 jan'], ['Volgende maand', 'ma 25 jan']]),
                          ('2027-01-31', [['Morgen', 'ma 1 feb'], ['Volgend weekend', 'za 6 feb'], ['Volgende week', 'ma 8 feb'], ['Volgende maand', 'zo 28 feb']])]:
        naar(pg, dag)
        kies(pg, 'later')
        assert opties() == verwacht
        pg.click('#t-sluit')
    naar(pg, '2026-12-23')
    kies(pg, 'later')
    pg.click('.optie >> text=Volgende week')
    wacht(pg, 400)
    assert item(gh, 'eerste') == {**TERUG['items'][1], 'herinner': '2026-12-28', 'gezien': '2026-12-23'}
    assert 'Komt terug op 28 december.' in pg.text_content('#toast') and kaartje(pg) == []
    # Op die dag staat het bovenaan, telt het mee in het getal en neemt het de plek van het kaartje van de dag in
    naar(pg, '2026-12-28')
    assert kaartje(pg) == ['Eerste'] and tekst(pg, '.bekijk .kopje') == ['Idee, herinnering van 28 dec']
    kies(pg, 'later')
    pg.fill('#t-datum', '2027-01-15')
    pg.click('#t-form button')
    wacht(pg, 400)
    assert item(gh, 'eerste')['herinner'] == '2027-01-15' and kaartje(pg) == []
    # Een antwoord handelt de herinnering af
    naar(pg, '2027-01-15')
    assert kaartje(pg) == ['Eerste']
    kies(pg, 'houden')
    assert item(gh, 'eerste') == {**TERUG['items'][1], 'gezien': '2027-01-15', 'rust': 56}


def test_kaartje_en_zondagoverzicht(maak, server):
    data = kopie(TERUG)
    data['overzicht'] = {'datum': '2026-12-27', 'terug': [{'id': 'tweede'}, {'id': 'derde'}, {'id': 'eerste', 'notitie': 'Erbij.'}]}
    gh = NepGitHub(data)
    pg = eigen(maak, server, 'nu', gh, dag='2026-12-27')
    # Wat in het overzicht stond gaat voor, met dezelfde knoppen; de notitie is alleen om te lezen
    assert tekst(pg, '#l-body .titel') == ['Tweede', 'Derde', 'Erbij.'] and kaartje(pg) == ['Tweede', 'Derde']
    kies(pg, 'houden')
    naar(pg, '2026-12-28')
    assert kaartje(pg) == ['Derde']
    kies(pg, 'houden')
    assert 'Morgen een andere.' in pg.text_content('#l-body')
    naar(pg, '2026-12-29')
    assert kaartje(pg) == ['Eerste']


def test_ongedaan_blijft_als_versturen_mislukt(maak, server):
    gh = NepGitHub(kopie(), alleen_lezen=True)
    pg = eigen(maak, server, 'nu', gh, netwerkfouten=True)
    pg.click('[data-klaar="haast"]')
    wacht(pg, 500)
    # De melding over de sleutel neemt de knop mee
    assert 'alleen lezen' in pg.text_content('#toast') and pg.is_visible('#toast button')
    pg.click('#toast button')
    wacht(pg, 500)
    assert rij(pg) == [] and not pg.query_selector('#l-sub .oud') and gh.geschreven == []
    assert pg.get_attribute('[data-klaar="haast"]', 'aria-pressed') == 'false'
    # Wat niet verstuurd is, blijft ook na vandaag staan
    pg.click('[data-klaar="haast"]')
    wacht(pg, 500)
    naar(pg, '2026-12-26')
    assert len(rij(pg)) == 1 and pg.get_attribute('[data-klaar="haast"]', 'aria-pressed') == 'true'


def test_klaar_bij_project_en_gedachte(maak, server):
    data = kopie()
    data['items'][-1]['status'] = 'stil'
    gh = NepGitHub(data)
    pg = eigen(maak, server, 'projecten/project', gh)
    pg.click('#d-body [data-klaar]')
    wacht(pg, 400)
    assert item(gh, 'project')['status'] == 'klaar' and tekst(pg, '.dmeta .pil') == ['Klaar']
    # Ongedaan maken zet de vorige status terug, Toch niet klaar maakt het lopend
    pg.click('#toast button')
    wacht(pg, 400)
    assert item(gh, 'project')['status'] == 'stil'
    pg.click('#d-body [data-klaar]')
    wacht(pg, 400)
    assert pg.text_content('#d-body [data-klaar]') == 'Toch niet klaar'
    pg.click('#d-body [data-klaar]')
    wacht(pg, 400)
    assert item(gh, 'project')['status'] == 'loopt'
    # Een gedachte of idee kan ook klaar zijn en verdwijnt dan uit Weer even bekijken
    pg.goto(server.url + '#ideeen/oud')
    wacht(pg, 300)
    pg.click('#d-body [data-klaar]')
    wacht(pg, 400)
    assert item(gh, 'oud')['status'] == 'klaar' and tekst(pg, '.dmeta .pil') == ['Idee', 'Klaar']
    pg.goto(server.url + '#nu')
    wacht(pg, 300)
    assert 'Oud idee' not in tekst(pg, '#l-body .titel')


def test_gedachte_invoeren_en_weghalen(maak, server):
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'projecten', gh)
    pg.click('#plus')
    assert pg.evaluate('document.activeElement.id') == 'n-tekst' and pg.is_disabled('#n-bewaar')
    lastig = 'Eén idee: "<b>vet</b>" & 🧠\nop twee regels'
    typ(pg, lastig)
    p = gh.data['postvak']
    assert len(p) == 1 and p[0]['tekst'] == lastig and p[0]['datum'] == '2026-12-25' and 'bij' not in p[0]
    assert gh.data['items'] == BEURT['items'] and gh.geschreven[0][0] == 'Postvak: nieuwe gedachte (vanuit de app)'
    assert not pg.is_visible('#nsheet')
    pg.goto(server.url + '#stroom')
    wacht(pg, 300)
    assert tekst(pg, '.wr .slbl') == ['Wacht op Claude'] and tekst(pg, '.wr .stxt') == [lastig]
    assert not pg.query_selector('.wr b')
    pg.click('.weghaal')
    wacht(pg, 400)
    assert 'postvak' not in gh.data and not pg.query_selector('.wr')


def test_aanvullen_bij_een_item(maak, server):
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'nu/haast', gh)
    pg.click('[data-aanvul]')
    assert pg.text_content('#nsheet-t') == 'Aanvullen: Haast'
    typ(pg, 'Herinner me donderdag.')
    assert [(p['bij'], p['tekst']) for p in gh.data['postvak']] == [('haast', 'Herinner me donderdag.')]
    assert tekst(pg, '#d-body .wr .stxt') == ['Herinner me donderdag.']
    # Zodra Claude het heeft verwerkt, verdwijnt het uit het postvak
    del gh.data['postvak']
    item(gh, 'haast')['notities'] = [{'datum': '2026-12-25', 'tekst': 'Herinner me donderdag.'}]
    pg.reload()
    wacht(pg)
    assert not pg.query_selector('#d-body .wr') and tekst(pg, '.tijd p') == ['Herinner me donderdag.']


def test_schrijven_overschrijft_niets_van_een_ander(maak, server):
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'nu', gh, netwerkfouten=True)

    def claude(g):
        g.data = kopie(g.data)
        g.data['items'].append({'id': 'nieuw', 'tak': 'gedachten', 'titel': 'Van Claude', 'sinds': '2026-12-25'})
        item(g, 'haast')['notities'] = [{'datum': '2026-12-25', 'tekst': 'Ook van Claude.'}]
    gh.tussendoor = claude
    pg.click('[data-klaar="haast"]')
    wacht(pg, 1500)
    # GitHub weigerde één keer; daarna staan beide wijzigingen erin
    assert gh.geweigerd == 1 and len(gh.geschreven) == 1
    assert item(gh, 'haast')['status'] == 'klaar' and item(gh, 'haast')['notities'][0]['tekst'] == 'Ook van Claude.'
    assert item(gh, 'nieuw')['titel'] == 'Van Claude' and rij(pg) == []


def test_zonder_internet_blijft_alles_bewaard(maak, server):
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'nu', gh, netwerkfouten=True)
    gh.modus = 'offline'
    pg.click('[data-klaar="haast"]')
    wacht(pg, 300)
    pg.click('#plus')
    typ(pg, 'In de trein bedacht.')
    assert pg.get_attribute('[data-klaar="haast"]', 'aria-pressed') == 'true' and len(rij(pg)) == 2
    assert pg.text_content('#l-sub .oud') == '2 wijzigingen nog niet verstuurd'
    # Ook na opnieuw openen, en verstuurd zodra het weer kan
    pg.reload()
    wacht(pg)
    assert pg.get_attribute('[data-klaar="haast"]', 'aria-pressed') == 'true' and gh.geschreven == []
    pg.goto(server.url + '#stroom')
    wacht(pg, 300)
    assert tekst(pg, '.wr .slbl') == ['Nog niet verstuurd']
    gh.modus = 'ok'
    pg.evaluate("dispatchEvent(new Event('online'))")
    wacht(pg, 500)
    assert [m for m, _ in gh.geschreven] == ['Klaar: Haast, Postvak: nieuwe gedachte (vanuit de app)']
    assert item(gh, 'haast')['status'] == 'klaar' and len(gh.data['postvak']) == 1
    assert rij(pg) == [] and not pg.query_selector('#l-sub .oud') and tekst(pg, '.wr .slbl') == ['Wacht op Claude']


def test_antwoord_kwijt_geeft_niets_dubbel(maak, server):
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'nu', gh, netwerkfouten=True)
    gh.antwoord_kwijt = True
    pg.click('#plus')
    typ(pg, 'Maar één keer.')
    assert len(rij(pg)) == 1
    pg.evaluate("dispatchEvent(new Event('online'))")
    wacht(pg, 500)
    assert [p['tekst'] for p in gh.data['postvak']] == ['Maar één keer.'] and len(gh.geschreven) == 1 and rij(pg) == []


def test_sleutel_die_alleen_mag_lezen(maak, server):
    gh = NepGitHub(kopie(), alleen_lezen=True)
    pg = eigen(maak, server, 'nu', gh, netwerkfouten=True)
    pg.click('[data-klaar="haast"]')
    wacht(pg, 400)
    assert pg.text_content('#l-sub .oud') == '1 wijziging nog niet verstuurd'
    pg.click('#l-sub .oud')
    wacht(pg, 200)
    assert 'alleen lezen' in pg.text_content('#f-msg') and pg.evaluate("document.getElementById('hulp').open")
    # Wissen vraagt eerst of de wachtende wijziging ook weg mag
    pg.click('#b-wis')
    assert 'niet is verstuurd' in pg.text_content('#f-msg') and len(rij(pg)) == 1
    # Met een sleutel die mag schrijven gaat de wijziging alsnog, ook als je de naam met andere hoofdletters typt
    gh.alleen_lezen = False
    pg.fill('#f-eig', 'Voorbeeld')
    pg.fill('#f-sl', 'andere-sleutel')
    pg.click('#form .primary')
    wacht(pg)
    assert item(gh, 'haast')['status'] == 'klaar' and rij(pg) == [] and not pg.query_selector('#l-sub .oud')


def test_getypte_tekst_raakt_niet_kwijt(maak, server):
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'nu', gh)
    pg.click('#plus')
    pg.fill('#n-tekst', 'Nog niet af')
    pg.reload()
    wacht(pg)
    pg.click('#plus')
    assert pg.input_value('#n-tekst') == 'Nog niet af'
    # Bij een ander item begint het veld leeg
    pg.press('#n-tekst', 'Escape')
    pg.goto(server.url + '#nu/haast')
    wacht(pg, 300)
    pg.click('[data-aanvul]')
    assert pg.input_value('#n-tekst') == ''
    assert gh.geschreven == []


def test_opmaak_van_het_bestand_blijft(maak, server):
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'nu', gh)
    pg.click('#plus')
    typ(pg, 'Een gedachte.')
    regels = gh.geschreven[0][1].split('\n')
    # Takken, notities en het postvak op één regel, items uitgeschreven, en een lege regel aan het eind
    assert '    { "id": "projecten", "naam": "Projecten", "kleur": "#FF8A4C" },' in regels
    assert '        { "datum": "2026-11-02", "tekst": "Een vergeten notitie." }' in regels
    assert '      "id": "haast",' in regels and '  "overzicht": {' in regels and regels[-1] == ''
    assert [r for r in regels if 'Een gedachte.' in r][0].startswith('    { "id": "p-')


def test_voorbeeld_kun_je_niet_wijzigen(maak, server):
    pg = maak('telefoon')
    pg.goto(server.url + '#nu')
    wacht(pg)
    assert not pg.is_visible('#plus') and not pg.query_selector('[data-klaar]')
    pg.goto(server.url + '#nu/tandarts')
    wacht(pg, 300)
    assert not pg.query_selector('.acties')


def test_invoeren_op_de_pc(maak, server):
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'projecten', gh, formaat='pc')
    assert pg.is_visible('#s-nieuw') and not pg.is_visible('#plus')
    pg.keyboard.press('n')
    pg.keyboard.type('Met de sneltoets n')
    pg.keyboard.press('Control+Enter')
    wacht(pg, 400)
    assert [p['tekst'] for p in gh.data['postvak']] == ['Met de sneltoets n'] and not pg.is_visible('#nsheet')


def test_volle_opslag_laat_je_tekst_staan(maak, server):
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'nu', gh)
    pg.click('#plus')
    pg.fill('#n-tekst', 'Past er niet meer bij.')
    pg.evaluate("(() => { Storage.prototype.setItem = () => { throw new Error('vol'); }; })()")
    pg.click('#n-bewaar')
    wacht(pg, 300)
    # Geen valse bevestiging: het veld blijft open met de tekst erin
    assert pg.is_visible('#nsheet') and pg.input_value('#n-tekst') == 'Past er niet meer bij.'
    assert 'niets gewijzigd' in pg.text_content('#toast') and gh.geschreven == []


def test_klaar_met_getal_als_id_en_eigen_tak(maak, server):
    data = kopie()
    data['items'].append({'id': 12, 'tak': 'boeken', 'titel': 'Een boek', 'sinds': '2026-12-01'})
    gh = NepGitHub(data)
    pg = eigen(maak, server, 'stroom/12', gh)
    pg.click('#d-body [data-klaar]')
    wacht(pg, 400)
    assert item(gh, 12)['status'] == 'klaar'
    # Weer open: het item krijgt geen status die het tot project maakt. De oude knop Ongedaan maken doet niets meer.
    pg.click('#d-body [data-klaar]')
    wacht(pg, 400)
    assert 'status' not in item(gh, 12)
    pg.clock.run_for(8000)
    assert pg.is_disabled('#toast button')
