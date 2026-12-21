"""Tests voor de Brein-app: tabbladen, kaart, zoeken, instellingen, verversen, offline en beveiliging."""
import json
import shutil

from conftest import HTML, VERSIE, NepGitHub, Server, tekst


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
    assert set(tekst(pg, '.sr .slbl')) == {'Gedachte'}
    assert len(pg.query_selector_all('.sr')) == 2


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
    pg.press('#q', 'Enter')
    wacht(pg, 200)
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
