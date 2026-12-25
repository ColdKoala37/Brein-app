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


def test_terug_naar_dezelfde_plek_in_de_lijst(maak, server):
    data = kopie()
    data['items'] = [{'id': 'p%d' % n, 'tak': 'projecten', 'titel': 'Project %d' % n, 'status': 'loopt', 'sinds': '2026-12-%02d' % (n + 1), 'waar': 'Hier sta ik.'} for n in range(20)]
    pg = eigen(maak, server, 'projecten', NepGitHub(data))
    plek = "document.getElementById('l-body').scrollTop"
    pg.evaluate(plek + ' = 700')
    pg.click('.pk >> text=Project 11')
    wacht(pg, 300)
    assert tekst(pg, '.dtitel') == ['Project 11'] and not pg.is_visible('#lijst')
    # Wat je op de pagina wijzigt, staat in de lijst zodra je teruggaat
    pg.click('#d-body [data-klaar="p11"]')
    wacht(pg, 300)
    pg.click('#d-terug')
    wacht(pg, 300)
    assert pg.evaluate(plek) == 700 and 'Project 11' not in tekst(pg, '.pk .titel') and len(tekst(pg, '.pk .titel')) == 19


def test_adres_dat_niet_bestaat(maak, server):
    for adres in ['constructor', '__proto__', 'bestaat-niet']:
        pg = maak('telefoon')
        pg.goto(server.url + '#projecten/' + adres)
        wacht(pg, 300)
        assert pg.is_visible('#lijst') and tekst(pg, '.pk .titel') == ['Scriptie', 'Fotoboek 2026']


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
    pg.click('#allesopen')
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


def test_kaart_maakt_alleen_wat_open_is(maak, server):
    soorten = "[...document.querySelectorAll('#origin .n')].map(e => e.className.replace('n k', ''))"
    pg = maak('telefoon')
    pg.goto(server.url + '#kaart')
    wacht(pg, 800)
    assert pg.evaluate("document.querySelectorAll('#origin .n:not([hidden])').length") == 5
    assert not {'note', 'detail', 'toggle'} & set(pg.evaluate(soorten))
    pg.click('.kbranch >> text=Ideeën')
    wacht(pg, 700)
    pg.click('.kbranch >> text=Projecten')
    wacht(pg, 700)
    pg.click('.kproject >> text=Scriptie')
    wacht(pg, 700)
    # De volgorde in de pagina is die van je brein, ook als je iets later opent. Zo klopt Tab.
    tekst_ = tekst(pg, '#origin .n:not([hidden])')
    assert tekst_.index('Projecten4') < tekst_.index('Ideeën4') and [t for t in tekst_ if t.startswith('Waar sta ik')]
    volgorde = pg.evaluate(soorten)
    assert volgorde.index('project') < volgorde.index('detail') and overlap(pg) == []
    # Wat dichtgaat, verdwijnt uit beeld en is niet aan te tikken. Halverwege weer openen kan ook.
    pg.click('.kbranch >> text=Projecten')
    wacht(pg, 150)
    pg.evaluate("[...document.querySelectorAll('.kbranch')].find(e => e.textContent.startsWith('Projecten')).click()")
    wacht(pg, 700)
    assert pg.is_visible('.kproject >> text=Scriptie') and pg.is_visible('.kdetail') and overlap(pg) == []
    pg.click('.kbranch >> text=Projecten')
    wacht(pg, 700)
    assert not pg.is_visible('.kproject >> text=Scriptie') and not pg.is_visible('.kdetail')
    assert pg.evaluate("[...document.querySelectorAll('.lijn')].filter(e => +e.style.opacity > 0).length") == len(tekst(pg, '#origin .n:not([hidden])')) - 1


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
    assert zoek(pg, 'scriptie') == {'Projecten': ['Scriptie | Feedback verwerken']}
    assert zoek(pg, 'bronnen') == {'Notities': ['Scriptie, 15 dec | Twee extra bronnen over aandacht gevonden.']}
    # Titel en notitie samen: de notitie
    assert zoek(pg, 'scriptie bronnen') == {'Notities': ['Scriptie, 15 dec | Twee extra bronnen over aandacht gevonden.']}
    # Verspreid over velden en notities: het project
    assert zoek(pg, 'methode bronnen') == {'Projecten': ['Scriptie | De methode staat in concept.']}
    assert zoek(pg, 'wandeling keuzes') == {'Gedachten': ['Helder na wandelen | Na een wandeling denk ik scherper na over lastige keuzes.']}
    # Hoofdletters en volgorde maken niet uit, elk woord wordt gemarkeerd
    assert zoek(pg, 'NAJAAR fotoboek') == {'Projecten': ['Fotoboek 2026 | Het najaar uitkiezen']}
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
    pg.evaluate("(() => { const c = JSON.parse(localStorage.getItem('brein.cache')); c.t = Date.now() - 3 * 3600000; localStorage.setItem('brein.cache', JSON.stringify(c)); localStorage.setItem('brein.opgehaald', c.t); })()")
    pg.reload()
    wacht(pg)
    assert pg.text_content('#l-sub .oud').startswith('Niet ververst sinds ')
    assert tekst(pg, '.pk .titel') == ['Scriptie', 'Fotoboek 2026']


def test_niets_nieuws_haalt_niets_op(maak, server):
    gh = NepGitHub(kopie())
    pg = maak('telefoon', sleutel=True, github=gh, netwerkfouten=True)
    pg.clock.install()
    pg.goto(server.url)
    wacht(pg)
    pg.clock.run_for(20000)
    tijd = lambda: int(pg.evaluate("localStorage.getItem('brein.opgehaald')"))
    minuut = lambda: (pg.clock.run_for(70000), wacht(pg, 200))
    titels = lambda: tekst(pg, '.pk .titel')
    assert gh.ongewijzigd == 0
    # Niets veranderd: een antwoord zonder inhoud. Het tijdstip loopt door, het bewaarde brein wordt niet opnieuw geschreven.
    pg.evaluate("(() => { window.keer = 0; const f = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (k === 'brein.cache') window.keer += 1; f.call(this, k, v); }; })()")
    eerst, lijst = tijd(), pg.query_selector('.pk')
    minuut()
    assert gh.ongewijzigd == 1 and tijd() > eerst and pg.evaluate('keer') == 0 and lijst.evaluate('e => e.isConnected')
    # Iets nieuws van Claude of een ander apparaat: dan wel
    gh.data['items'].append({'id': 'vers', 'tak': 'projecten', 'titel': 'Vers project', 'status': 'loopt', 'sinds': '2026-12-24'})
    minuut()
    assert 'Vers project' in titels() and gh.ongewijzigd == 1 and pg.evaluate('keer') == 1
    minuut()
    assert gh.ongewijzigd == 2
    # Na een storing haalt hij één keer het hele bestand op
    gh.modus = 'offline'
    minuut()
    gh.modus = 'ok'
    minuut()
    assert gh.ongewijzigd == 2 and not pg.query_selector('#l-sub .oud')
    # Opnieuw openen: het bewaarde brein staat er meteen, en GitHub bevestigt dat het klopt
    pg.reload()
    wacht(pg)
    assert 'Vers project' in titels() and gh.ongewijzigd == 3
    # Bekijk het voorbeeld en dan verversen: nooit een 304 op het verkeerde brein
    pg.evaluate("document.getElementById('b-voorbeeld').click()")
    wacht(pg, 300)
    assert tekst(pg, '#l-sub') == ['Voorbeeldinhoud']
    pg.evaluate("document.getElementById('b-ververs').click()")
    wacht(pg, 300)
    assert 'Vers project' in titels() and gh.ongewijzigd == 3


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


def test_lettertypes_uit_de_bewaarde_kopie(maak, tmp_path):
    from conftest import APP
    kopie = tmp_path / 'app'
    shutil.copytree(APP, kopie, ignore=shutil.ignore_patterns('.git', 'tests', '.github'))
    eigen = Server(kopie)
    try:
        pg = maak('telefoon', service_worker=True, netwerkfouten=True)
        pg.goto(eigen.url)
        wacht(pg, 800)
        pg.evaluate('navigator.serviceWorker.ready.then(() => true)')
        wacht(pg, 800)
        # Staan ze niet meer op de server, dan merkt de app daar niets van: hij vraagt er niet naar
        shutil.rmtree(kopie / 'fonts')
        pg.reload()
        wacht(pg, 800)
        assert pg.evaluate("document.fonts.ready.then(() => [...document.fonts].filter(f => f.status === 'loaded').length)") >= 3
        assert pg.evaluate("fetch('fonts/inter-latin-400-normal.woff2').then(r => r.status)") == 200
        # Andere bestanden vraagt hij wel eerst aan het net
        (kopie / 'voorbeeld.json').write_text('{"items": []}', encoding='utf-8')
        assert pg.evaluate("fetch('voorbeeld.json', { cache: 'no-cache' }).then(r => r.json())") == {'items': []}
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
    assert tekst(pg, '.dmeta .kpil')[:4] == ['Taak', 'Later', 'Half uur', 'Nog 3 dagen']
    assert pg.text_content('.ddata') == 'Sinds 2 december 2026, geen notities. Uiterlijk 28 december 2026'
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
    # Na opnieuw openen en zonder de knop onderin zet je hem op dezelfde plek terug
    pg.reload()
    wacht(pg)
    assert 'Tik nog eens om terug te zetten' in pg.text_content('#l-body') and 'Al gedaan' not in pg.text_content('#l-body')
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


def test_klare_taak_niet_bij_alle_taken(maak, server):
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'nu', gh)
    kies = lambda w: (pg.click('#l-rij .chip[data-w="%s"]' % w), wacht(pg, 200))
    kies('alles')
    voor = tekst(pg, '#l-body .titel')
    assert 'Al gedaan' not in voor and {'Haast', 'Grote klus'} <= set(voor)
    # Afvinken haalt de taak daar meteen weg, en Ongedaan maken zet hem terug
    pg.click('[data-klaar="haast"]')
    wacht(pg, 400)
    zonder = [t for t in voor if t != 'Haast']
    assert item(gh, 'haast')['status'] == 'klaar' and tekst(pg, '#l-body .titel') == zonder
    assert 'Alle taken %d' % len(zonder) in tekst(pg, '#l-rij .chip')
    pg.click('#toast button')
    wacht(pg, 400)
    assert 'status' not in item(gh, 'haast') and tekst(pg, '#l-body .titel') == voor
    # Terugzetten kan bij Klaar, en die dag ook bij Nu, zelfs als de taak daar niet stond
    for w in ['klaar', 'nu']:
        kies('nu')
        assert 'Grote klus' not in tekst(pg, '#l-body .titel')
        kies('alles')
        pg.click('[data-klaar="groot"]')
        wacht(pg, 400)
        assert 'Grote klus' not in tekst(pg, '#l-body .titel')
        kies(w)
        pg.click('[data-klaar="groot"][aria-pressed="true"]')
        wacht(pg, 400)
        assert 'status' not in item(gh, 'groot'), w
        kies('alles')
        assert tekst(pg, '#l-body .titel') == voor, w


def test_klare_taak_niet_op_de_kaart(maak, server):
    data = kopie()
    data['takken'] = data['takken'] + [{'id': 'opruimen', 'naam': 'Opruimen', 'kleur': '#B18CFF'}]
    data['items'] += [
        {'id': 'sokken', 'tak': 'opruimen', 'titel': 'Sokken', 'sinds': '2026-12-20', 'status': 'klaar', 'klaarop': '2026-12-21'},
        {'id': 'kast', 'tak': 'opruimen', 'titel': 'Kast', 'sinds': '2026-12-20'},
        {'id': 'idee-af', 'tak': 'ideeen', 'titel': 'Idee af', 'sinds': '2026-11-02', 'status': 'klaar', 'klaarop': '2026-12-20'},
        {'id': 'project-af', 'tak': 'projecten', 'titel': 'Project af', 'sinds': '2026-11-02', 'status': 'klaar', 'klaarop': '2026-12-20'},
    ]
    gh = NepGitHub(data)
    pg = eigen(maak, server, 'kaart', gh)
    kaartjes = lambda: set(tekst(pg, '#origin .kl'))
    aantal = lambda: pg.eval_on_selector_all('.kbranch', "l => Object.fromEntries(l.map(e => [e.firstChild.textContent, +e.querySelector('.cnt').textContent]))")
    pg.click('#allesopen')
    wacht(pg, 700)
    # Alleen wat je moest doen verdwijnt, en het telt niet meer mee in het getal bij de tak
    assert not kaartjes() & {'Al gedaan', 'Sokken'} and {'Haast', 'Kast', 'Idee af', 'Project af'} <= kaartjes()
    voor = aantal()
    # Een taak die je vanaf de kaart afvinkt, is daar meteen weg; Ongedaan maken zet hem terug
    pg.goto(server.url + '#kaart/haast')
    wacht(pg, 400)
    pg.click('#d-body [data-klaar="haast"]')
    wacht(pg, 400)
    pg.evaluate("location.hash = '#kaart'")
    wacht(pg, 700)
    assert item(gh, 'haast')['status'] == 'klaar' and 'Haast' not in kaartjes()
    assert {k: voor[k] - n for k, n in aantal().items() if n != voor[k]} == {'Nog te doen': 1}
    # Alles staat bij Aan de beurt onder Klaar, en is daar terug te zetten. Ook wat je opruimde: dat is geen project.
    pg.evaluate("location.hash = '#nu'")
    wacht(pg, 300)
    pg.click('#l-rij .chip[data-w="klaar"]')
    assert tekst(pg, '#l-body .titel') == ['Haast', 'Sokken', 'Idee af', 'Al gedaan']
    assert tekst(pg, '#l-body .tsub')[1] == 'Opruimen, klaar op 21 dec'
    pg.click('[data-klaar="haast"]')
    pg.click('[data-klaar="sokken"]')
    wacht(pg, 400)
    assert 'status' not in item(gh, 'haast') and 'status' not in item(gh, 'sokken')
    pg.evaluate("location.hash = '#kaart'")
    wacht(pg, 700)
    assert {'Haast', 'Sokken'} <= kaartjes()
    pg.evaluate("location.hash = '#projecten'")
    wacht(pg, 300)
    assert 'Klaar 1' in tekst(pg, '#l-rij .chip')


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
    assert not pg.query_selector('.acties') and pillen(pg) == []
    # Stappen en verbanden kun je wel bekijken
    pg.goto(server.url + '#projecten/scriptie')
    wacht(pg, 300)
    assert tekst(pg, '.eerst .stpt') == ['Feedback verwerken'] and tekst(pg, '.hpil') == ['Helder na wandelen']
    assert not pg.query_selector('#d-body button') and pg.text_content('.bkop .sinds') == 'sinds 8 dec'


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


# Keuzes op de pagina, verbanden en stappen

KLUS = {
    'schema': 'brein/1', 'titel': 'Test', 'bijgewerkt': '2026-12-20', 'takken': VOORBEELD['takken'],
    'items': [
        {'id': 'tuin', 'tak': 'projecten', 'titel': 'Tuinhuis', 'status': 'loopt', 'sinds': '2026-12-01', 'waar': 'De fundering ligt.', 'waarsinds': '2026-12-10',
         'stappen': [{'tekst': 'Tekenen', 'klaar': '2026-12-08'}, {'tekst': 'Hout bestellen'}, {'tekst': 'Muren zetten'}, {'tekst': 'Dak leggen'}],
         'notities': [{'datum': '2026-12-05', 'tekst': 'Vier bij drie meter.'}, {'datum': '2026-12-12', 'tekst': 'Met een raam op het zuiden.'}]},
        {'id': 'boek', 'tak': 'projecten', 'titel': 'Fotoboek', 'status': 'loopt', 'sinds': '2026-12-02', 'waar': 'Tot en met mei.', 'volgende': 'De zomer uitkiezen.'},
        {'id': 'cursus', 'tak': 'projecten', 'titel': 'Cursus gitaar', 'status': 'loopt', 'sinds': '2026-12-20', 'herinner': '2027-01-10'},
        {'id': 'bank', 'tak': 'ideeen', 'titel': 'Bankje bij het tuinhuis', 'sinds': '2026-12-03', 'tekst': 'Van resthout.'},
        {'id': 'rust', 'tak': 'gedachten', 'titel': 'Tijd voor mezelf', 'sinds': '2026-12-04'},
        {'id': 'verf', 'tak': 'te-doen', 'titel': 'Verf kopen', 'sinds': '2026-12-22', 'matrix': 'later', 'moeite': 'klein', 'deadline': '2026-12-31'},
        {'id': 'zaag', 'tak': 'te-doen', 'titel': 'Zaag lenen?', 'sinds': '2026-12-24', 'voorstel': 'inplannen'},
    ],
}
pillen = lambda pg: tekst(pg, '.dmeta .kpil')
melding = lambda pg: pg.evaluate("document.getElementById('toast').firstChild.textContent")


def tik(pg, wat, keuze=None):
    """Tikt op een knop en, als er een blad opengaat, op een keuze daarin."""
    pg.click(wat if wat[0] in '.#[' else '#d-body [data-kies="' + wat + '"]')
    if keuze:
        pg.click('.sheet:not([hidden]) .optie:has-text("' + keuze + '")')
    wacht(pg, 400)


def ongedaan(pg):
    pg.click('#toast button')
    wacht(pg, 400)


def pagina(pg, server, waar):
    pg.goto(server.url + '#' + waar)
    wacht(pg, 250)


def test_keuzes_per_soort(maak, server):
    data = kopie(KLUS)
    data['items'].append({'id': 'af', 'tak': 'te-doen', 'titel': 'Al gedaan', 'sinds': '2026-12-05', 'matrix': 'nu-doen', 'status': 'klaar', 'klaarop': '2026-12-20'})
    pg = eigen(maak, server, 'gedachten/rust', NepGitHub(data))
    # Alleen wat bij de soort past
    for waar, verwacht in [('stroom/rust', ['Gedachte', 'Later terugzien', 'Hoort bij']),
                           ('ideeen/bank', ['Idee', 'Vastzetten', 'Later terugzien', 'Hoort bij']),
                           ('projecten/tuin', ['Project', 'Loopt', 'Later terugzien', 'Hoort bij']),
                           ('projecten/cursus', ['Project', 'Loopt', 'Terug op 10 jan', 'Hoort bij']),
                           ('nu/verf', ['Taak', 'Later', 'Half uur', 'Nog 6 dagen', 'Later terugzien', 'Hoort bij'])]:
        pagina(pg, server, waar)
        assert pillen(pg) == verwacht
        # Genoeg ruimte voor een vinger, en niets valt buiten het scherm
        assert pg.eval_on_selector_all('.dmeta .kpil', """l => l.every(e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e, '::after');
          return r.right <= innerWidth && r.height - parseFloat(s.top) - parseFloat(s.bottom) >= 44; })""")
    # Wat klaar is, wijzig je pas weer als het openstaat
    pagina(pg, server, 'nu/af')
    assert pillen(pg) == [] and tekst(pg, '.dmeta .pil') == ['Taak', 'Klaar']


def test_keuzes_bij_een_taak(maak, server):
    gh = NepGitHub(kopie(KLUS))
    pg = eigen(maak, server, 'nu/verf', gh)
    pg.click('[data-kies="matrix"]')
    assert pg.eval_on_selector_all('.optie[aria-pressed="true"] .onaam', 'l => l.map(e => e.textContent)') == ['Later']
    wacht(pg, 100)
    pg.keyboard.press('Escape')
    assert not pg.is_visible('#osheet') and gh.geschreven == []
    tik(pg, 'matrix', 'Inplannen')
    assert item(gh, 'verf')['matrix'] == 'inplannen' and gh.geschreven[-1][0] == 'Plek: Verf kopen (vanuit de app)'
    tik(pg, 'moeite', 'Groot werk')
    tik(pg, 'deadline', 'Vandaag')
    tik(pg, 'herinner', 'Morgen')
    assert item(gh, 'verf') == {**KLUS['items'][5], 'matrix': 'inplannen', 'moeite': 'groot', 'deadline': '2026-12-25', 'herinner': '2026-12-26'}
    assert pillen(pg) == ['Taak', 'Inplannen', 'Groot werk', 'Vandaag de laatste dag', 'Terug op 26 dec', 'Hoort bij']
    # Een eigen datum, en alles weer weghalen
    pg.click('[data-kies="deadline"]')
    assert tekst(pg, '#t-opties .optie') == ['Vandaagvr 25 dec', 'Deze weekzo 27 dec', 'Deze maanddo 31 dec', 'Volgende weekzo 3 jan']
    assert pg.input_value('#t-datum') == '2026-12-25'
    pg.fill('#t-datum', '2027-02-01')
    pg.click('#t-form button')
    wacht(pg, 400)
    assert item(gh, 'verf')['deadline'] == '2027-02-01'
    for wat in ['deadline', 'herinner']:
        pg.click('[data-kies="' + wat + '"]')
        tik(pg, '#t-leeg')
    tik(pg, 'matrix', 'Geen plek')
    assert item(gh, 'verf') == {'id': 'verf', 'tak': 'te-doen', 'titel': 'Verf kopen', 'sinds': '2026-12-22', 'moeite': 'groot'}
    assert pillen(pg) == ['Taak', 'Plek', 'Groot werk', 'Uiterste datum', 'Later terugzien', 'Hoort bij']
    # Zonder datum is er niets om weg te halen
    pg.click('[data-kies="deadline"]')
    assert not pg.is_visible('#t-leeg')


def test_voorstel_van_claude(maak, server):
    data = kopie(KLUS)
    data['items'] += [{'id': 'gek', 'tak': 'te-doen', 'titel': 'Onbekend voorstel', 'sinds': '2026-12-20', 'voorstel': 'ooit'},
                      {'id': 'al', 'tak': 'te-doen', 'titel': 'Staat er al', 'sinds': '2026-12-20', 'matrix': 'later', 'voorstel': 'later'}]
    gh = NepGitHub(data)
    pg = eigen(maak, server, 'nu', gh)
    assert 'Nog 2 staan bij Alle taken, waarvan 1 met een voorstel van Claude.' in pg.text_content('#l-body')
    # In de lijst bevestigt één tik het voorstel, zonder de taak te openen
    pg.click('#l-rij .chip[data-w="alles"]')
    assert tekst(pg, '.taak .voorstel') == ['Inplannen?']
    tik(pg, '.taak .voorstel')
    assert item(gh, 'zaag') == {'id': 'zaag', 'tak': 'te-doen', 'titel': 'Zaag lenen?', 'sinds': '2026-12-24', 'matrix': 'inplannen'}
    assert pg.is_visible('#lijst') and melding(pg) == 'Plek: Inplannen.'
    ongedaan(pg)
    assert item(gh, 'zaag') == KLUS['items'][6] and tekst(pg, '.taak .voorstel') == ['Inplannen?']
    # Op de pagina kun je ook een andere plek kiezen. Het voorstel vervalt dan.
    pagina(pg, server, 'nu/zaag')
    assert pillen(pg) == ['Taak', 'Inplannen?', '', 'Moeite', 'Uiterste datum', 'Later terugzien', 'Hoort bij']
    pg.click('.kduo [data-kies="matrix"]')
    assert tekst(pg, '.optie.voorstel .ovan') == ['Voorstel van Claude']
    tik(pg, '.optie >> text=Snel afhandelen')
    assert item(gh, 'zaag')['matrix'] == 'afhandelen' and 'voorstel' not in item(gh, 'zaag')
    ongedaan(pg)
    # In Stroom staat het voorstel bij de nieuwe taak
    pagina(pg, server, 'stroom')
    tik(pg, '.sr .voorstel')
    assert item(gh, 'zaag')['matrix'] == 'inplannen' and pg.evaluate('location.hash') == '#stroom'


def test_andere_soort(maak, server):
    gh = NepGitHub(kopie(KLUS))
    pg = eigen(maak, server, 'nu/verf', gh)
    # Wat alleen bij een taak hoort, gaat weg. Ongedaan maken zet alles terug.
    tik(pg, 'soort', 'Idee')
    assert item(gh, 'verf') == {'id': 'verf', 'tak': 'ideeen', 'titel': 'Verf kopen', 'sinds': '2026-12-22'}
    assert melding(pg) == 'Is nu een idee.' and pillen(pg)[0] == 'Idee'
    ongedaan(pg)
    assert gh.data['items'] == KLUS['items']
    # Een idee dat een project wordt, loopt en staat niet meer vast. De omschrijving blijft.
    pagina(pg, server, 'ideeen/bank')
    tik(pg, 'vast')
    assert item(gh, 'bank')['vast'] is True and pillen(pg)[1] == 'Vastgezet'
    tik(pg, 'soort', 'Project')
    assert item(gh, 'bank') == {**KLUS['items'][3], 'tak': 'projecten', 'status': 'loopt'}
    ongedaan(pg)
    tik(pg, 'vast')
    assert gh.data['items'] == KLUS['items']
    # Een project dat een gedachte wordt, houdt zijn stand en stappen
    pagina(pg, server, 'projecten/tuin')
    tik(pg, 'soort', 'Gedachte')
    assert item(gh, 'tuin') == {k: v for k, v in {**KLUS['items'][0], 'tak': 'gedachten'}.items() if k != 'status'}
    assert tekst(pg, '.bkop h3') == ['Waar sta ik'] and len(pg.query_selector_all('.stappen .rond')) == 4
    # Dezelfde soort kiezen verandert niets
    n = len(gh.geschreven)
    tik(pg, 'soort', 'Gedachte')
    assert len(gh.geschreven) == n


def test_project_stil_en_klaar(maak, server):
    gh = NepGitHub(kopie(KLUS))
    pg = eigen(maak, server, 'projecten/tuin', gh)
    tik(pg, 'status', 'Stil')
    assert item(gh, 'tuin')['status'] == 'stil' and melding(pg) == 'Ligt nu stil. Staat bij Stil.' and pillen(pg)[1] == 'Stil'
    tik(pg, 'status', 'Loopt')
    assert item(gh, 'tuin') == KLUS['items'][0]
    tik(pg, 'status', 'Klaar')
    assert item(gh, 'tuin') == {**KLUS['items'][0], 'status': 'klaar', 'klaarop': '2026-12-25'}
    assert pillen(pg) == [] and not pg.query_selector('#d-body [data-stap], #d-body [data-kies="waar"]')
    ongedaan(pg)
    assert item(gh, 'tuin') == KLUS['items'][0]


def test_aanvullen_wordt_een_notitie(maak, server):
    gh = NepGitHub(kopie(KLUS))
    pg = eigen(maak, server, 'projecten/tuin', gh)
    pg.click('[data-aanvul]')
    assert pg.text_content('#nsheet-t') == 'Aanvullen: Tuinhuis' and pg.get_attribute('#n-claude', 'aria-checked') == 'false'
    typ(pg, 'Toch een schuifdeur.\nVan glas.')
    # Meteen bij de notities, zonder het postvak
    assert item(gh, 'tuin')['notities'][2:] == [{'datum': '2026-12-25', 'tekst': 'Toch een schuifdeur.\nVan glas.'}] and 'postvak' not in gh.data
    assert tekst(pg, '.tijd p')[0] == 'Toch een schuifdeur.\nVan glas.' and gh.geschreven[-1][0] == 'Notitie: Tuinhuis (vanuit de app)'
    ongedaan(pg)
    assert gh.data['items'] == KLUS['items']
    # Twee keer hetzelfde komt er één keer in, en Ongedaan maken haalt de eerste dan niet weg
    for _ in range(2):
        pg.click('[data-aanvul]')
        typ(pg, 'Ik herinner me een plan van opa.')
    assert [n['tekst'] for n in item(gh, 'tuin')['notities']].count('Ik herinner me een plan van opa.') == 1 and 'postvak' not in gh.data
    assert pg.text_content('#toast') == 'Dat staat er al.' and not pg.is_visible('#toast button')


def test_aanvullen_voor_claude(maak, server):
    gh = NepGitHub(kopie())
    pg = eigen(maak, server, 'nu/haast', gh)
    pg.click('[data-aanvul]')
    # Vraag je om een herinnering, dan gaat de schakelaar vanzelf om
    pg.fill('#n-tekst', 'Herinner me donderdag.')
    assert pg.get_attribute('#n-claude', 'aria-checked') == 'true' and pg.text_content('#n-uitleg').startswith('Claude verwerkt dit.')
    pg.click('#n-bewaar')
    wacht(pg, 400)
    assert [(p['bij'], p['tekst']) for p in gh.data['postvak']] == [('haast', 'Herinner me donderdag.')] and 'notities' not in item(gh, 'haast')
    assert tekst(pg, '#d-body .wr .stxt') == ['Herinner me donderdag.']
    # Zodra Claude het heeft verwerkt, verdwijnt het uit het postvak
    del gh.data['postvak']
    item(gh, 'haast')['notities'] = [{'datum': '2026-12-25', 'tekst': 'Herinner me donderdag.'}]
    pg.reload()
    wacht(pg)
    assert not pg.query_selector('#d-body .wr') and tekst(pg, '.tijd p') == ['Herinner me donderdag.']
    # Heb je hem zelf aangeraakt, dan blijft hij staan zoals jij wilt
    pg.click('[data-aanvul]')
    pg.click('#n-claude')
    assert pg.get_attribute('#n-claude', 'aria-checked') == 'true'
    pg.click('#n-claude')
    pg.type('#n-tekst', 'Claude vond dit een goed plan, herinner ik me.')
    assert pg.get_attribute('#n-claude', 'aria-checked') == 'false'
    pg.click('#n-bewaar')
    wacht(pg, 400)
    assert len(item(gh, 'haast')['notities']) == 2 and 'postvak' not in gh.data


def test_notitie_bij_een_item_dat_verdween(maak, server):
    gh = NepGitHub(kopie(KLUS))
    pg = eigen(maak, server, 'ideeen/bank', gh, netwerkfouten=True)

    def weg(g):
        g.data = kopie(g.data)
        g.data['items'] = [i for i in g.data['items'] if i['id'] != 'bank']
    gh.tussendoor = weg
    pg.click('[data-aanvul]')
    typ(pg, 'Met een kussen.')
    wacht(pg, 800)
    # De tekst gaat niet verloren, maar wacht in het postvak
    assert [(p['tekst'], p['datum']) for p in gh.data['postvak']] == [('Met een kussen.', '2026-12-25')] and rij(pg) == []
    # Hetzelfde bij Bijwerken, en als de app al weet dat het item weg is terwijl jij nog typt
    pagina(pg, server, 'projecten/tuin')
    pg.click('[data-kies="waar"]')
    gh.data['items'] = [i for i in gh.data['items'] if i['id'] != 'tuin']
    typ(pg, 'De muren staan.')
    pagina(pg, server, 'projecten/boek')
    tik(pg, 'staperbij')
    gh.data['items'] = [i for i in gh.data['items'] if i['id'] != 'boek']
    naar(pg, '2026-12-26')
    typ(pg, 'Drukken')
    assert [(p['tekst'], p['datum'], p.get('bij')) for p in gh.data['postvak'][1:]] == [('De muren staan.', '2026-12-25', None), ('Drukken', '2026-12-26', None)]


def test_verplaatsen_in_stroom(maak, server):
    data = kopie(KLUS)
    data['items'][0]['notities'] += [{'datum': '2026-12-25', 'tekst': 'Resthout is voor het bankje.'}, {'datum': '2026-12-25', 'tekst': 'Tweede van vandaag.'}]
    data['items'][5]['notities'] = [{'datum': '2026-12-24', 'tekst': 'Blauwe verf voor het tuinhuis.'}]
    gh = NepGitHub(data)
    pg = eigen(maak, server, 'stroom', gh)
    # Alleen bij wat van vandaag of gisteren is, staat de plek als knop
    assert pg.eval_on_selector_all('button.swat', 'l => l.map(e => [e.dataset.id, e.textContent])') == [['tuin', '2 notities'], ['zaag', 'nieuwe taak'], ['verf', 'notitie']]
    # Iets nieuws krijgt een andere soort
    tik(pg, '.swat[data-id="zaag"]', 'Gedachte')
    assert item(gh, 'zaag') == {'id': 'zaag', 'tak': 'gedachten', 'titel': 'Zaag lenen?', 'sinds': '2026-12-24'}
    ongedaan(pg)
    # Een notitie gaat naar een ander item. Wat dezelfde woorden heeft, staat bovenaan.
    pg.click('.swat[data-id="verf"]')
    assert tekst(pg, '#o-lijst .onaam')[:2] == ['Tuinhuis', 'Bankje bij het tuinhuis'] and pg.text_content('#o-wat') == 'Blauwe verf voor het tuinhuis.'
    tik(pg, '.optie >> text=Tuinhuis')
    assert 'notities' not in item(gh, 'verf') and item(gh, 'tuin')['notities'][2] == {'datum': '2026-12-24', 'tekst': 'Blauwe verf voor het tuinhuis.'}
    ongedaan(pg)
    assert gh.data['items'] == data['items']
    # Bij meer notities op een dag kies je eerst welke
    pg.click('.swat[data-id="tuin"]')
    assert tekst(pg, '#o-lijst .onaam') == ['Resthout is voor het bankje.', 'Tweede van vandaag.']
    pg.click('.optie >> text=Resthout')
    pg.fill('#o-zoek', 'bank')
    assert tekst(pg, '#o-lijst .onaam') == ['Bankje bij het tuinhuis']
    pg.press('#o-zoek', 'Enter')
    wacht(pg, 400)
    assert item(gh, 'bank')['notities'] == [{'datum': '2026-12-25', 'tekst': 'Resthout is voor het bankje.'}] and len(item(gh, 'tuin')['notities']) == 3
    ongedaan(pg)
    assert gh.data['items'] == data['items']


def test_verband_aan_twee_kanten(maak, server):
    gh = NepGitHub(kopie(KLUS))
    pg = eigen(maak, server, 'ideeen/bank', gh)
    tik(pg, 'verband', 'Tuinhuis')
    assert item(gh, 'bank')['hoortbij'] == ['tuin'] and 'hoortbij' not in item(gh, 'tuin')
    assert tekst(pg, '.hpil') == ['Tuinhuis'] and melding(pg) == 'Hoort nu bij Tuinhuis.'
    # Een tik brengt je ernaartoe, en daar staat het ook
    pg.click('.hpil')
    wacht(pg, 300)
    assert tekst(pg, '.dtitel') == ['Tuinhuis'] and tekst(pg, '.hpil') == ['Bankje bij het tuinhuis']
    # Nog een erbij vanaf deze kant, en dan de eerste los
    tik(pg, 'verband', 'Zaag lenen')
    assert item(gh, 'tuin')['hoortbij'] == ['zaag'] and melding(pg) == 'Hoort nu bij Zaag lenen?'
    pg.click('#d-body [data-kies="verband"]')
    assert set(pg.eval_on_selector_all('.optie[aria-pressed="true"] .onaam', 'l => l.map(e => e.textContent)')) == {'Bankje bij het tuinhuis', 'Zaag lenen?'}
    tik(pg, '.optie >> text=Bankje')
    assert 'hoortbij' not in item(gh, 'bank') and tekst(pg, '.hpil') == ['Zaag lenen?']
    ongedaan(pg)
    assert set(tekst(pg, '.hpil')) == {'Bankje bij het tuinhuis', 'Zaag lenen?'}


def test_verband_op_de_kaart(maak, server):
    data = kopie(KLUS)
    data['items'][3]['hoortbij'] = ['tuin', 'bestaat-niet']
    data['items'][0]['hoortbij'] = ['bank']
    lijn = "() => [...document.querySelectorAll('.band')].map(e => [+e.style.opacity, e.getAttribute('d').length > 20])"
    pg = eigen(maak, server, 'kaart', NepGitHub(data))
    # Eén stippellijn, ook als het verband dubbel genoteerd staat. Hij komt in beeld zodra beide kanten openstaan.
    assert pg.evaluate(lijn) == [[0, False]]
    pg.click('.kbranch >> text=Projecten')
    wacht(pg, 700)
    assert pg.evaluate(lijn) == [[0, False]]
    pg.click('#allesopen')
    wacht(pg, 900)
    assert pg.evaluate(lijn) == [[1, True]]
    # De open stappen staan er ook allemaal
    assert 'DaarnaMuren zetten\nDak leggen' in tekst(pg, '.kdetail')


def test_stappen(maak, server):
    gh = NepGitHub(kopie(KLUS))
    pg = eigen(maak, server, 'projecten', gh)
    kaart = lambda: tekst(pg, '.pk[href$="tuin"] .stap .tekst')
    stappen = lambda: [(s['tekst'], s.get('klaar', '')) for s in item(gh, 'tuin').get('stappen', [])]
    # De eerste open stap staat op de kaart
    assert kaart() == ['Hout bestellen']
    pagina(pg, server, 'projecten/tuin')
    assert tekst(pg, '.stappen > ol .stpt') == ['Hout bestellen', 'Muren zetten', 'Dak leggen'] and tekst(pg, '.gedaan .stpt') == ['Tekenen']
    tik(pg, '.rond[data-stap="1"]')
    assert stappen()[1] == ('Hout bestellen', '2026-12-25') and tekst(pg, '.eerst .stpt') == ['Muren zetten']
    # Hij blijft tot morgen op zijn plek staan en het toetsenbord blijft op dezelfde knop
    assert tekst(pg, '.stappen > ol .stpt')[0] == 'Hout bestellen' and pg.evaluate("document.activeElement.getAttribute('data-stap')") == '1'
    tik(pg, '.rond[data-stap="1"]')
    assert gh.data['items'] == KLUS['items']
    tik(pg, '.rond[data-stap="1"]')
    ongedaan(pg)
    assert gh.data['items'] == KLUS['items']
    tik(pg, '.rond[data-stap="1"]')
    naar(pg, '2026-12-26')
    assert tekst(pg, '.stappen > ol .stpt') == ['Muren zetten', 'Dak leggen'] and tekst(pg, '.gedaan .stpt') == ['Tekenen', 'Hout bestellen']
    # Meer stappen in één keer, zonder lege of dubbele regels
    tik(pg, 'staperbij')
    typ(pg, 'Deur ophangen\n\n  Ramen zetten  \nDak leggen\nDeur ophangen')
    assert stappen()[2:] == [('Muren zetten', ''), ('Dak leggen', ''), ('Deur ophangen', ''), ('Ramen zetten', '')] and melding(pg) == '2 stappen erbij.'
    assert gh.geschreven[-1][0] == 'Stap erbij: Tuinhuis (vanuit de app)'
    # Als eerste doen, tekst wijzigen, weghalen; elk terug te draaien
    voor = stappen()
    tik(pg, '.stpt[data-stap="4"]', 'Als eerste doen')
    assert tekst(pg, '.eerst .stpt') == ['Deur ophangen']
    ongedaan(pg)
    assert stappen() == voor
    tik(pg, '.stpt[data-stap="3"]', 'Tekst wijzigen')
    assert pg.input_value('#n-tekst') == 'Dak leggen'
    typ(pg, 'Dak leggen met Sam')
    assert stappen()[3] == ('Dak leggen met Sam', '')
    ongedaan(pg)
    tik(pg, '.stpt[data-stap="2"]', 'Weghalen')
    assert ('Muren zetten', '') not in stappen()
    ongedaan(pg)
    assert stappen() == voor
    # Terug naar de kaart
    pagina(pg, server, 'projecten')
    assert kaart() == ['Muren zetten']


def test_oud_vak_volgende_wordt_een_stap(maak, server):
    gh = NepGitHub(kopie(KLUS))
    pg = eigen(maak, server, 'projecten/boek', gh)
    assert tekst(pg, '.eerst .stpt') == ['De zomer uitkiezen.']
    # Zolang je niets aan de stappen doet, blijft het bestand zoals het was
    tik(pg, 'staperbij')
    typ(pg, 'Drukken')
    assert item(gh, 'boek') == {'id': 'boek', 'tak': 'projecten', 'titel': 'Fotoboek', 'status': 'loopt', 'sinds': '2026-12-02', 'waar': 'Tot en met mei.',
                                'stappen': [{'tekst': 'De zomer uitkiezen.'}, {'tekst': 'Drukken'}]}
    tik(pg, '.rond[data-stap="0"]')
    assert tekst(pg, '.eerst .stpt') == ['Drukken']
    # Een stap die klaar is, telt als laatste keer: het project komt bovenaan
    pagina(pg, server, 'projecten')
    assert tekst(pg, '.pk .titel')[0] == 'Fotoboek'


def test_waar_sta_ik_bijwerken(maak, server):
    gh = NepGitHub(kopie(KLUS))
    pg = eigen(maak, server, 'projecten/tuin', gh)
    assert pg.text_content('.bkop .sinds') == 'sinds 10 dec'
    # Wat je hier begint te typen, blijft bewaard en staat niet ineens bij Aanvullen
    pg.click('[data-kies="waar"]')
    pg.fill('#n-tekst', 'Half af')
    pg.click('#n-sluit')
    pg.click('[data-aanvul]')
    assert pg.input_value('#n-tekst') == ''
    pg.click('#n-sluit')
    pg.click('[data-kies="waar"]')
    assert pg.input_value('#n-tekst') == 'Half af'
    pg.fill('#n-tekst', '')
    # De tekst van nu staat eronder, en je kunt hem overnemen om hem aan te passen
    assert pg.input_value('#n-tekst') == '' and pg.text_content('#n-oudtekst') == 'De fundering ligt.' and not pg.is_visible('#r-claude')
    pg.click('#n-over')
    assert pg.input_value('#n-tekst') == 'De fundering ligt.'
    typ(pg, 'De muren staan.')
    verwacht = {**KLUS['items'][0], 'waar': 'De muren staan.', 'waarsinds': '2026-12-25', 'notities': [
        KLUS['items'][0]['notities'][0], {'datum': '2026-12-10', 'tekst': 'De fundering ligt.'}, KLUS['items'][0]['notities'][1]]}
    assert item(gh, 'tuin') == verwacht and pg.text_content('.bkop .sinds') == 'sinds 25 dec'
    ongedaan(pg)
    assert gh.data['items'] == KLUS['items']
    # Zonder datum gaat de oude tekst naar de notities van vandaag, en bij een leeg vak heet de knop Invullen
    pagina(pg, server, 'projecten/boek')
    pg.click('[data-kies="waar"]')
    typ(pg, 'Tot en met juni.')
    assert item(gh, 'boek')['notities'] == [{'datum': '2026-12-25', 'tekst': 'Tot en met mei.'}]
    pagina(pg, server, 'projecten/cursus')
    assert pg.text_content('[data-kies="waar"]') == 'Invullen'
    pg.click('[data-kies="waar"]')
    assert not pg.is_visible('#n-oud')
    typ(pg, 'Gitaar geleend.')
    assert item(gh, 'cursus') == {**KLUS['items'][2], 'waar': 'Gitaar geleend.', 'waarsinds': '2026-12-25'}
    # Een nieuwe stand telt als laatste keer, dus het project komt bovenaan
    pagina(pg, server, 'projecten')
    assert tekst(pg, '.pk .titel') == ['Fotoboek', 'Tuinhuis', 'Cursus gitaar']


def test_project_wacht_nog(maak, server):
    gh = NepGitHub(kopie(KLUS))
    pg = eigen(maak, server, 'projecten', gh)
    # Een datum in de toekomst: onderaan, op één regel
    assert tekst(pg, '.pk .titel') == ['Tuinhuis', 'Fotoboek', 'Cursus gitaar'] and tekst(pg, '.zgroep') == ['Wacht nog']
    assert tekst(pg, '.pk.wacht .lbl') == ['vanaf 10 jan']
    pg.click('.seg button[data-w="bord"]')
    wacht(pg, 200)
    assert tekst(pg, '.kolom:nth-child(2) .bk .titel') == ['Tuinhuis', 'Fotoboek', 'Cursus gitaar'] and tekst(pg, '.kolom:nth-child(2) .bk.rust .tekst') == ['Vanaf 10 jan']
    pg.click('.seg button[data-w="lijst"]')
    # Op de dag zelf staat het er weer gewoon tussen
    naar(pg, '2027-01-10')
    assert tekst(pg, '.zgroep') == [] and not pg.query_selector('.pk.wacht')
    pagina(pg, server, 'projecten/cursus')
    tik(pg, 'herinner', 'Volgende maand')
    pagina(pg, server, 'projecten')
    assert tekst(pg, '.pk.wacht .lbl') == ['vanaf 10 feb']


def test_nieuwe_wijzigingen_niet_dubbel(maak, server):
    # Het antwoord van GitHub raakt telkens kwijt, dus de app stuurt alles nog een keer
    gh = NepGitHub(kopie(KLUS))
    pg = eigen(maak, server, 'projecten/tuin', gh, netwerkfouten=True)

    def nog_eens():
        n = len(gh.geschreven)
        assert len(rij(pg)) == 1
        pg.evaluate("dispatchEvent(new Event('online'))")
        wacht(pg, 400)
        assert len(gh.geschreven) == n and rij(pg) == []
    gh.antwoord_kwijt = True
    pg.click('[data-aanvul]')
    typ(pg, 'Maar één keer.')
    nog_eens()
    gh.antwoord_kwijt = True
    pg.click('[data-kies="waar"]')
    typ(pg, 'De muren staan.')
    nog_eens()
    gh.antwoord_kwijt = True
    tik(pg, 'staperbij')
    typ(pg, 'Deur ophangen')
    nog_eens()
    gh.antwoord_kwijt = True
    tik(pg, 'verband', 'Bankje')
    nog_eens()
    t = item(gh, 'tuin')
    assert [n['tekst'] for n in t['notities']] == ['Vier bij drie meter.', 'De fundering ligt.', 'Met een raam op het zuiden.', 'Maar één keer.']
    assert [s['tekst'] for s in t['stappen']] == ['Tekenen', 'Hout bestellen', 'Muren zetten', 'Dak leggen', 'Deur ophangen'] and t['hoortbij'] == ['bank']


def test_stappen_van_twee_kanten_tegelijk(maak, server):
    gh = NepGitHub(kopie(KLUS))
    pg = eigen(maak, server, 'projecten/tuin', gh, netwerkfouten=True)

    def claude(g):
        g.data = kopie(g.data)
        t = item(g, 'tuin')
        t['stappen'].insert(1, {'tekst': 'Vergunning vragen'})
        t['notities'].append({'datum': '2026-12-25', 'tekst': 'Van Claude.'})
    gh.tussendoor = claude
    pg.click('.rond[data-stap="1"]')
    wacht(pg, 1500)
    # De tik geldt voor de stap die je zag, niet voor wat er nu op die plek staat
    assert gh.geweigerd == 1 and [(s['tekst'], s.get('klaar')) for s in item(gh, 'tuin')['stappen']][1:3] == [('Vergunning vragen', None), ('Hout bestellen', '2026-12-25')]
    assert item(gh, 'tuin')['notities'][-1]['tekst'] == 'Van Claude.' and rij(pg) == []

    def ook_verband(g):
        g.data = kopie(g.data)
        item(g, 'bank')['hoortbij'] = ['tuin']
    gh.tussendoor = ook_verband
    tik(pg, 'verband', 'Bankje')
    wacht(pg, 1000)
    # Hetzelfde verband van twee kanten komt er één keer in
    assert item(gh, 'bank')['hoortbij'] == ['tuin'] and 'hoortbij' not in item(gh, 'tuin') and rij(pg) == []


def test_opmaak_van_stappen_en_verbanden(maak, server):
    data = kopie(KLUS)
    data['items'][0]['hoortbij'] = ['bank', 'verf']
    gh = NepGitHub(data)
    pg = eigen(maak, server, 'projecten/tuin', gh)
    tik(pg, '.rond[data-stap="1"]')
    tekst_ = gh.geschreven[0][1]
    assert '      "stappen": [\n        { "tekst": "Tekenen", "klaar": "2026-12-08" },\n        { "tekst": "Hout bestellen", "klaar": "2026-12-25" },\n' in tekst_
    assert '      "hoortbij": ["bank", "verf"]' in tekst_


def test_zoeken_in_alle_stappen(maak, server):
    pg = eigen(maak, server, 'zoek', NepGitHub(kopie(KLUS)))
    zoek(pg, 'dak')
    assert tekst(pg, '#l-body .titel') == ['Tuinhuis'] and 'Dak leggen' in pg.text_content('#l-body')


def test_pc_houdt_het_item_voor_je(maak, server):
    gh = NepGitHub(kopie(KLUS))
    pg = eigen(maak, server, 'projecten', gh, formaat='pc')
    assert tekst(pg, '.dtitel') == ['Tuinhuis']
    # Het eerste project staat vanzelf open. Leg je het stil, dan verdwijnt het uit de lijst maar niet onder je handen.
    tik(pg, 'status', 'Stil')
    assert tekst(pg, '.dtitel') == ['Tuinhuis'] and 'Tuinhuis' not in tekst(pg, '.pk .titel') and pillen(pg)[1] == 'Stil'
    # Met een muis kun je in een lijst met zoekveld meteen typen, en Enter kiest de eerste
    pg.click('#d-body [data-kies="verband"]')
    wacht(pg, 150)
    pg.keyboard.type('verf')
    pg.keyboard.press('Enter')
    wacht(pg, 400)
    assert item(gh, 'tuin')['hoortbij'] == ['verf'] and tekst(pg, '.hpil') == ['Verf kopen']
