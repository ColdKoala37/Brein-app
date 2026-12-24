"""Gedeelde onderdelen voor de tests van de Brein-app.

De tests starten een eigen webserver voor de app en bootsen api.github.com na.
Ze gebruiken alleen voorbeeld.json: nooit een echt brein en nooit een echte sleutel.
"""
import base64
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

APP = Path(__file__).resolve().parent.parent
HTML = (APP / 'index.html').read_text(encoding='utf-8')
VERSIE = re.search(r"const VERSIE = '([0-9.]+)'", HTML).group(1)
VOORBEELD = json.loads((APP / 'voorbeeld.json').read_text(encoding='utf-8'))

FORMATEN = {
    'telefoon': dict(viewport={'width': 393, 'height': 760}, has_touch=True, is_mobile=True),
    'ipad': dict(viewport={'width': 820, 'height': 1180}, has_touch=True, is_mobile=True),
    'pc': dict(viewport={'width': 1280, 'height': 820}),
}

SLEUTEL = ("localStorage.setItem('brein.instellingen', JSON.stringify("
           "{eig: 'voorbeeld', ops: 'Brein-data', pad: 'brein.json', sl: 'nep-sleutel'}));")

# Meldt elke schending van de beveiligingsregel als fout in de console
CSP_MELDER = ("document.addEventListener('securitypolicyviolation', (e) => "
              "{ console.error('CSP ' + e.violatedDirective + ' ' + e.blockedURI); });")


def vrije_poort():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


class Server:
    """Een gewone webserver voor de map van de app."""

    def __init__(self, map=APP):
        self.map = map
        self.poort = vrije_poort()
        self.proc = None
        self.start()

    def start(self):
        self.proc = subprocess.Popen(
            [sys.executable, '-m', 'http.server', str(self.poort), '-b', '127.0.0.1', '-d', str(self.map)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:
                socket.create_connection(('127.0.0.1', self.poort), 0.2).close()
                return
            except OSError:
                time.sleep(0.1)
        raise RuntimeError('De webserver startte niet.')

    def stop(self):
        if self.proc:
            self.proc.terminate()
            self.proc.wait()
            self.proc = None

    @property
    def url(self):
        return f'http://127.0.0.1:{self.poort}/'


class NepGitHub:
    """Speelt api.github.com na. modus: ok, offline of 401.

    Schrijven gaat zoals bij GitHub: alleen met de sha van het bestand dat er nu staat, anders een 409.
    alleen_lezen geeft een 403, net als bij een sleutel zonder schrijfrecht. tussendoor(self) loopt één keer, vlak
    voor een schrijfverzoek aankomt: zo schrijft er iemand anders tussendoor. antwoord_kwijt slaat het schrijven wel
    op, maar het antwoord komt niet aan. Elk antwoord op een leesverzoek krijgt een ETag; stuurt de app die mee en is er
    niets veranderd, dan volgt een 304 zonder inhoud (geteld in ongewijzigd).
    """

    def __init__(self, data=None, alleen_lezen=False):
        self.modus = 'ok'
        self.data = data or VOORBEELD
        self.aanroepen = 0
        self.alleen_lezen = alleen_lezen
        self.tussendoor = None
        self.antwoord_kwijt = False
        self.geschreven = []    # (boodschap, tekst) per gelukte keer
        self.geweigerd = 0
        self.ongewijzigd = 0

    def tekst(self):
        return json.dumps(self.data, ensure_ascii=False)

    def sha(self):
        ruw = self.tekst().encode()
        return hashlib.sha1(b'blob %d\0' % len(ruw) + ruw).hexdigest()

    def schrijf(self, route, cors):
        if self.alleen_lezen:
            route.fulfill(status=403, headers=cors, body='{"message": "Resource not accessible by personal access token"}')
            return
        if self.tussendoor:
            doe, self.tussendoor = self.tussendoor, None
            doe(self)
        v = json.loads(route.request.post_data)
        if v.get('sha') != self.sha():
            self.geweigerd += 1
            route.fulfill(status=409, headers=cors, body='{"message": "brein.json does not match"}')
            return
        tekst = base64.b64decode(v['content'], validate=True).decode()
        self.data = json.loads(tekst)
        self.geschreven.append((v['message'], tekst))
        if self.antwoord_kwijt:
            self.antwoord_kwijt = False
            route.abort('connectionreset')
            return
        route.fulfill(status=200, headers=cors, body='{}')

    def __call__(self, route):
        # Dezelfde CORS-regels als api.github.com
        cors = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'Authorization, Content-Type, If-None-Match',
                'Access-Control-Expose-Headers': 'ETag',
                'Access-Control-Allow-Methods': 'GET, POST, PATCH, PUT, DELETE'}
        if route.request.method == 'OPTIONS':
            route.fulfill(status=204, headers=cors)
            return
        self.aanroepen += 1
        if self.modus == 'offline':
            route.abort('internetdisconnected')
        elif self.modus == '401':
            route.fulfill(status=401, headers=cors, body='{}')
        elif route.request.method == 'PUT':
            self.schrijf(route, cors)
        elif 'object+json' in route.request.headers['accept']:
            # GitHub knipt base64 af op 60 tekens per regel
            inhoud = base64.encodebytes(self.tekst().encode()).decode()
            route.fulfill(status=200, headers={**cors, 'Content-Type': 'application/json'},
                          body=json.dumps({'type': 'file', 'encoding': 'base64', 'content': inhoud, 'sha': self.sha()}))
        elif route.request.headers.get('if-none-match') == '"' + self.sha() + '"':
            self.ongewijzigd += 1
            route.fulfill(status=304, headers={**cors, 'ETag': '"' + self.sha() + '"'})
        else:
            route.fulfill(status=200, headers={**cors, 'Content-Type': 'application/vnd.github.raw+json', 'ETag': '"' + self.sha() + '"'},
                          body=self.tekst())


@pytest.fixture(scope='session')
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('BREIN_CHROME') or None, args=['--no-sandbox'])
        yield b
        b.close()


@pytest.fixture(scope='session')
def server():
    s = Server()
    yield s
    s.stop()


@pytest.fixture
def maak(browser):
    """Maakt een pagina. Na de test mag er geen fout in de pagina of de console staan,
    behalve mislukte verzoeken als de test die verwacht."""
    gemaakt = []

    def _maak(formaat='telefoon', sleutel=False, github=None, service_worker=False, netwerkfouten=False, negeer=(), init=''):
        ctx = browser.new_context(service_workers='allow' if service_worker else 'block', **FORMATEN[formaat])
        ctx.add_init_script("localStorage.setItem('brein.welkom', '1');" + (SLEUTEL if sleutel else '') + init)
        ctx.add_init_script(CSP_MELDER)
        if github:
            ctx.route('https://api.github.com/**', github)
        pg = ctx.new_page()
        pg.set_default_timeout(10000)
        fouten = []
        pg.on('pageerror', lambda e: fouten.append('Paginafout: ' + str(e)))

        def console(m):
            if m.type != 'error':
                return
            if netwerkfouten and 'Failed to load resource' in m.text:
                return
            if any(n in m.text for n in negeer):
                return
            fouten.append('Console: ' + m.text)
        pg.on('console', console)
        gemaakt.append((ctx, fouten))
        return pg

    yield _maak
    alle = [f for _, fouten in gemaakt for f in fouten]
    for ctx, _ in gemaakt:
        ctx.close()
    assert not alle, alle


def tekst(pg, selector):
    return pg.eval_on_selector_all(selector, 'els => els.map(e => e.textContent.trim())')
