"""The built page (site/index.html) in a real browser, without a window.

Uses choreographer, which kaleido already installs, and the Edge or Chrome on
this machine. The page is served from this computer, so no internet is needed.
Rebuild the page first (src/build_map.py) if its code has changed.
"""

import asyncio
import functools
import http.server
import json
import textwrap
import threading
import time

import choreographer
import pandas as pd
import pytest
from choreographer.errors import ChromeNotFoundError

import build_map
from sources import PROCESSED_DIR, PROJECT_ROOT

SITE = PROJECT_ROOT / "site"

# Runs before the page's own scripts, so no early error is missed.
COLLECT_ERRORS = """
window.pageErrors = [];
addEventListener("error", e => pageErrors.push(e.message));
addEventListener("unhandledrejection", e => pageErrors.push(String(e.reason)));
document.addEventListener("securitypolicyviolation", e => pageErrors.push("CSP blocked " + e.blockedURI));
"""
# The page is ready when the countries are drawn and the start-up code has run.
READY = """window.mapDrawn === true && window.decorateRuns > 0
           && document.querySelectorAll(".choroplethlayer path").length > 0"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Page:
    """Small synchronous wrapper around one browser tab."""

    def __init__(self, runner, tab, url):
        self.runner, self.tab, self.url = runner, tab, url

    def command(self, name, **params):
        reply = self.runner.run(asyncio.wait_for(self.tab.send_command(name, params=params), 20))
        assert "error" not in reply, reply
        return reply["result"]

    def js(self, code):
        """Run JavaScript in the page and return its value."""
        reply = self.command("Runtime.evaluate", expression=code, awaitPromise=True, returnByValue=True)
        assert "exceptionDetails" not in reply, reply
        return reply["result"].get("value")

    def wait_for(self, condition, seconds=15):
        """Wait until a JavaScript condition is true."""
        end = time.time() + seconds
        while time.time() < end:
            if self.js(f"Boolean({condition})"):
                return
            self.runner.run(asyncio.sleep(0.05))
        pytest.fail(f"still not true after {seconds} s: {condition}")

    def settle(self):
        """Let the page draw two frames (its redraws wait for the next frame)."""
        self.js("new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => done(1))))")

    def open(self, width=1280, height=900):
        self.command("Emulation.setDeviceMetricsOverride", width=width, height=height,
                     deviceScaleFactor=1, mobile=width < 600)
        self.js("window.oldPage = true")   # so the page being left cannot pass as the new one
        self.command("Page.navigate", url=self.url)
        self.wait_for(f"!window.oldPage && {READY}")
        self.settle()

    def click(self, selector):
        self.js(f"document.querySelector({json.dumps(selector)}).click()")
        self.settle()

    def view(self):
        """The map's zoom and centre."""
        return self.js("""[map.layout.geo.projection.scale, map.layout.geo.center.lon,
                           map.layout.geo.center.lat].map(v => +v.toFixed(3))""")

    def europe(self):
        self.click("[data-view=europe]")
        self.wait_for("Math.abs(map.layout.geo.center.lon - 8) < 0.01")
        self.settle()

    def map_point(self):
        """A point on the map, in window coordinates. Scrolls to the map first:
        on a phone it starts below the visible part of the page."""
        return self.js("""(() => { const frame = document.querySelector(".map-frame");
                                   frame.scrollIntoView({block: "center", behavior: "instant"});
                                   const r = frame.getBoundingClientRect();
                                   return [r.x + r.width * 0.6, r.y + r.height * 0.4]; })()""")

    def mouse(self, kind, x, y, button="none", buttons=0):
        self.command("Input.dispatchMouseEvent", type=kind, x=x, y=y, button=button, buttons=buttons,
                     clickCount=0 if kind == "mouseMoved" else 1)

    def drag(self, button, buttons):
        x, y = self.map_point()
        self.mouse("mouseMoved", x, y)
        self.mouse("mousePressed", x, y, button, buttons)
        self.mouse("mouseMoved", x - 60, y, button, buttons)
        self.mouse("mouseReleased", x - 60, y, button)
        self.settle()


@pytest.fixture(scope="module")
def tab():
    """One browser and one local web server for all tests in this file."""
    handler = functools.partial(QuietHandler, directory=str(SITE))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with asyncio.Runner() as runner:
            try:
                browser = choreographer.Browser(headless=True)
            except ChromeNotFoundError:
                pytest.skip("needs Edge or Chrome")
            runner.run(browser.open())
            try:
                page = Page(runner, runner.run(browser.create_tab("about:blank")),
                            f"http://127.0.0.1:{server.server_port}/index.html")
                page.command("Page.enable")
                # Otherwise the browser follows this computer's light/dark setting.
                page.command("Emulation.setEmulatedMedia",
                             features=[{"name": "prefers-color-scheme", "value": "light"}])
                page.command("Page.addScriptToEvaluateOnNewDocument", source=COLLECT_ERRORS)
                yield page
            finally:
                runner.run(browser.close())
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture
def page(tab):
    """The page freshly loaded, with no saved theme or colour choice, and no
    error during the test."""
    tab.open()
    yield tab
    errors = tab.js("pageErrors")
    tab.js("localStorage.clear()")
    assert errors == []


# --- drawing -----------------------------------------------------------------

def test_page_was_rebuilt_after_the_last_code_change():
    tables, years, snapshot, _ = build_map.load_tables()
    script = build_map.page_script(tables, years, [str(y) for y in years] + [build_map.LATEST], snapshot)
    html = (SITE / "index.html").read_text(encoding="utf-8")
    assert script in html, "run src/build_map.py"
    assert textwrap.indent(build_map.page_css(), "  ") in html, "run src/build_map.py"
    assert build_map.plotly_script() in html, "run src/build_map.py"


@pytest.mark.parametrize("width", [1280, 390])
def test_every_country_is_drawn_from_this_site_only(page, width):
    page.open(width=width)
    assert page.js("document.querySelectorAll('.choroplethlayer path').length") == len(build_map.SCOPE)
    hosts = page.js("""[...new Set(performance.getEntriesByType("resource")
                        .filter(r => r.name.startsWith("http")).map(r => new URL(r.name).hostname))]""")
    assert hosts == ["127.0.0.1"]


@pytest.mark.parametrize("width", [320, 360, 390, 660, 768, 1280])
def test_no_legend_text_is_cut_off(page, width):
    page.open(width=width)
    cut = page.js("""(() => { const box = map.querySelector(".legend .bg").getBoundingClientRect();
        return [...map.querySelectorAll(".legend text")].filter(text => {
            const r = text.getBoundingClientRect(); return r.right > Math.min(box.right, innerWidth) || r.bottom > box.bottom;
        }).map(text => text.textContent); })()""")
    assert cut == []


# Country codes of the paths with a hatch, and of those with a dashed outline.
HATCHED = """[...document.querySelectorAll(".choroplethlayer path")]
             .filter(p => p.style.fill.includes("hatch-")).map(p => p.__data__.loc).sort()"""
DASHED = """[...document.querySelectorAll(".choroplethlayer path")]
            .filter(p => p.style.strokeDasharray).map(p => p.__data__.loc).sort()"""


def test_oecd_values_are_hatched_and_older_data_is_dashed(page):
    snapshot = pd.read_csv(PROCESSED_DIR / "snapshot_median_mean_ratio.csv", keep_default_na=False)
    _, older_before = build_map.latest_years(snapshot)
    assert page.js(HATCHED) == sorted(snapshot.loc[snapshot["source"] == "OECD", "country"])
    assert page.js(DASHED) == sorted(snapshot.loc[snapshot["income_year"] < older_before, "country"])


# --- moving the map ----------------------------------------------------------

def test_only_the_left_button_drags(page):
    page.europe()
    start = page.view()
    page.drag("right", 2)
    assert page.view() == start
    page.drag("left", 1)
    assert page.view() != start


def test_map_does_not_stick_when_the_button_release_is_lost(page):
    page.europe()
    start = page.view()
    page.js("""(() => {
      const [x, y] = %s;
      const event = (type, x, button, buttons) => new PointerEvent(type, {pointerId: 77, pointerType: "mouse",
        isPrimary: true, bubbles: true, cancelable: true, clientX: x, clientY: y, button, buttons});
      document.elementFromPoint(x, y).dispatchEvent(event("pointerdown", x, 0, 1));
      for (let i = 1; i <= 5; i++) { window.dispatchEvent(event("pointermove", x - 20 * i, -1, 0)); }
    })()""" % json.dumps(page.map_point()))
    page.settle()
    assert page.view() == start


def test_wheel_zooms_in_and_never_out_past_the_world(page):
    world = page.view()
    x, y = page.map_point()
    page.command("Input.dispatchMouseEvent", type="mouseWheel", x=x, y=y, deltaX=0, deltaY=-500)
    page.wait_for("map.layout.geo.projection.scale > 1.5")
    page.command("Input.dispatchMouseEvent", type="mouseWheel", x=x, y=y, deltaX=0, deltaY=5000)
    page.wait_for("map.layout.geo.projection.scale < 1.001")
    page.settle()
    assert page.view() == pytest.approx(world, abs=0.01)


def test_wheel_zooms_towards_the_cursor(page):
    page.europe()
    x, y = page.map_point()
    under_cursor = f"""(() => {{ const r = document.querySelector("#map .main-svg").getBoundingClientRect();
        return map._fullLayout.geo._subplot.projection.invert([{x} - r.left, {y} - r.top]); }})()"""
    before = page.js(under_cursor)
    page.command("Input.dispatchMouseEvent", type="mouseWheel", x=x, y=y, deltaX=0, deltaY=-200)
    page.wait_for("map.layout.geo.projection.scale > 4")
    page.settle()
    assert page.js(under_cursor) == pytest.approx(before, abs=0.2)   # degrees


def test_pinch_zooms_on_a_phone(page):
    page.open(width=390, height=800)
    page.command("Emulation.setTouchEmulationEnabled", enabled=True, maxTouchPoints=2)
    try:
        x, y = page.map_point()

        def fingers(kind, gap):
            points = [{"x": x - gap, "y": y, "id": 1}, {"x": x + gap, "y": y, "id": 2}] if gap else []
            page.command("Input.dispatchTouchEvent", type=kind, touchPoints=points)

        fingers("touchStart", 20)
        for gap in (30, 40, 50, 60):
            fingers("touchMove", gap)
        fingers("touchEnd", 0)
        page.settle()
        assert page.view()[0] > 1.5
    finally:
        page.command("Emulation.setTouchEmulationEnabled", enabled=False)


# --- table -------------------------------------------------------------------

def press(page, key, code):
    text = {"text": "\r"} if key == "Enter" else {}
    page.command("Input.dispatchKeyEvent", type="keyDown", key=key, code=key, windowsVirtualKeyCode=code, **text)
    page.command("Input.dispatchKeyEvent", type="keyUp", key=key, code=key, windowsVirtualKeyCode=code)


def test_table_can_be_opened_by_keyboard_and_fits_a_phone(page):
    page.open(width=390, height=800)
    for _ in range(30):   # Tab from the top of the page until the table's control has focus
        press(page, "Tab", 9)
        if page.js("document.activeElement.matches('.data-table summary')"):
            break
    else:
        pytest.fail("Tab never reaches the table")
    press(page, "Enter", 13)
    page.settle()
    assert page.js("document.querySelector('.data-table').open") is True
    assert page.js("document.querySelectorAll('.data-table tbody tr').length") == len(build_map.SCOPE)
    # Wide tables scroll in their own box; the page itself must not.
    assert page.js("document.documentElement.scrollWidth <= innerWidth")


# --- buttons -----------------------------------------------------------------

def test_theme_is_applied_and_remembered(page):
    page.click("[data-theme-button=dark]")
    for _ in range(2):
        assert page.js("document.documentElement.dataset.theme") == "dark"
        assert page.js("map.layout.paper_bgcolor") == build_map.THEMES["dark"]["surface"]
        page.open()   # second round: after loading the page again


def test_continuous_colours_show_the_colour_bar(page):
    bar = f"map.data[{build_map.COLORBAR_TRACE}].visible"
    assert page.js(bar) is False
    page.click("[data-color-mode=continuous]")
    assert page.js(bar) is True
    page.click("[data-color-mode=tiers]")
    assert page.js(bar) is False


def test_play_runs_through_the_years_and_pause_stops_it(page):
    page.click("[data-play]")
    page.wait_for("document.getElementById('year-note').textContent.includes('Income year 2003')")
    assert page.js("document.querySelector('[data-play]').textContent") == "Pause"
    assert page.js(DASHED) == []   # the older-data outline belongs to the latest view only

    page.click("[data-play]")
    note = page.js("document.getElementById('year-note').textContent")
    page.runner.run(asyncio.sleep(1))   # longer than one step (0.7 s)
    assert page.js("document.querySelector('[data-play]').textContent") == "Play"
    assert page.js("document.getElementById('year-note').textContent") == note
