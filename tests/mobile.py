"""Exercise the rendered home page and its own local scripts in headless Chromium."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from bs4 import BeautifulSoup
from django.conf import settings
from django.contrib.staticfiles import finders


def mobile_menu(soup):
    browser = os.environ.get('BAKERY_BROWSER') or next(
        (shutil.which(name) for name in ['chromium', 'google-chrome', 'msedge', 'chrome']
         if shutil.which(name)), r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
    for element in soup.select('link[rel=stylesheet],script[src]'):
        attr = 'src' if element.name == 'script' else 'href'
        path = element[attr].removeprefix(settings.STATIC_URL)
        element[attr] = Path(finders.find(path)).as_uri()

    probe = soup.new_tag('script')
    probe.string = """
    window.addEventListener('load', () => {
        const visible = el => el && el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden';
        const menu = () => Array.from(document.querySelectorAll('nav a[href]'))
            .filter(visible).map(a => a.innerText.trim());
        const button = document.querySelector('[aria-label="Mobile menu"]');
        const before = menu();
        if (visible(button)) button.click();
        setTimeout(() => {
            document.body.dataset.probe = JSON.stringify({before, after: menu()});
        }, 700);
    });
    """
    soup.body.append(probe)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        page = Path(folder) / 'home.html'
        page.write_text(str(soup), encoding='utf-8')
        result = subprocess.run([
            browser, '--headless', '--disable-gpu', '--no-first-run', '--disable-background-networking',
            '--user-data-dir=' + str(Path(folder) / 'profile'), '--window-size=480,800',
            '--virtual-time-budget=2000', '--dump-dom', page.as_uri(),
        ], capture_output=True, timeout=30, check=True)
        rendered = BeautifulSoup(result.stdout.decode('utf-8'), 'html.parser')
        return json.loads(rendered.body['data-probe'])
