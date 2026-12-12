"""The setup check (doctor.py): the static address scan, the proxy tripwire and the exit code rules."""
import subprocess
import sys

import conftest  # noqa: F401  (puts the scripts on the path)
import doctor


def test_scan_flags_a_fetched_address_and_allows_names(tmp_path):
    code = tmp_path / "plugin"
    (code / "tests").mkdir(parents=True)
    (code / "ok.js").write_text("/*! Lib 1.0 https://lib.example.com licence */\n"
                                "const NS = 'http://www.w3.org/2000/svg';\n"
                                "const local = 'http://127.0.0.1:9222/json/list';\n", encoding="utf-8")
    (code / "schema.json").write_text('{\n  "$schema": "https://json-schema.org/draft/2020-12/schema"\n}\n',
                                      encoding="utf-8")
    (code / "tests" / "data.py").write_text("URL = 'https://example.org/docs'\n", encoding="utf-8")
    (code / "notes.md").write_text("See https://example.org for more.\n", encoding="utf-8")
    (code / "sample.html").write_text("<pre>reply = fetch(order_id)</pre>\n", encoding="utf-8")  # text, not code
    assert doctor.scan_code([code]) == ([], 3)
    (code / "sample.html").write_text("<pre>x</pre>\n<script>\nfetch(api)\n</script>\n", encoding="utf-8")
    assert doctor.scan_code([code])[0] == [f"{code / 'sample.html'}:3  network call fetch("]
    (code / "sample.html").unlink()

    (code / "page.html").write_text('<link rel="stylesheet" href="https://fonts.example.com/css">\n',
                                    encoding="utf-8")
    (code / "get.py").write_text("from urllib.request import urlopen\nurlopen(make_url())\n", encoding="utf-8")
    bad, files = doctor.scan_code([code])
    assert files == 4
    assert any("page.html:1  https://fonts.example.com/css" in b for b in bad)
    assert any("get.py:2  network call urlopen(" in b for b in bad)


def test_a_socket_call_is_flagged_and_a_socket_block_is_not(tmp_path):
    """code_runs.py blocks the network inside a run by assigning a refusing function to
    socket.create_connection; that reaches nothing. Calling it does."""
    code = tmp_path / "plugin"
    code.mkdir()
    (code / "guard.py").write_text("import socket\nsocket.create_connection = socket.getaddrinfo = _blocked\n",
                                   encoding="utf-8")
    assert doctor.scan_code([code]) == ([], 1)
    (code / "call.py").write_text("import socket\nsocket.create_connection (('example.org', 80))\n", encoding="utf-8")
    assert doctor.scan_code([code])[0] == [f"{code / 'call.py'}:2  network call socket.create_connection ("]


def test_the_plugins_own_code_passes_the_scan():
    """The shipped scripts of both plugins pass their own offline scan (beat_sync.mjs, like
    page_checks.mjs, drives the browser over its DevTools port on 127.0.0.1)."""
    roots = [conftest.PLUGIN] + ([doctor.engine_skill()] if doctor.engine_skill().exists() else [])
    bad, files = doctor.scan_code(roots)
    assert files > 0 and bad == []


def test_the_tripwire_sees_a_request_that_honours_the_proxy():
    guard = doctor.start_guard()
    try:
        before = len(doctor._Guard.seen)
        code = ("import urllib.request\n"
                "try:\n    urllib.request.urlopen('http://example.invalid/x', timeout=10)\n"
                "except Exception:\n    pass\n")
        subprocess.run([sys.executable, "-c", code], env=doctor.child_env(), timeout=60, check=True)
        assert len(doctor._Guard.seen) == before + 1
        assert "example.invalid" in doctor._Guard.seen[-1]
    finally:
        guard.shutdown()
        doctor._GUARD_URL = ""


def test_optional_failures_do_not_fail_the_run(monkeypatch, capsys):
    """A laptop without video passes: only core (and offline, when asked) items decide the exit code."""
    def core_ok(r):
        r.add("core", True, "core thing")

    def optional_fail(r):
        r.add("optional", False, "video thing", "install it")

    for name in ("check_python", "check_node", "check_kit", "check_engine", "check_mcp"):
        monkeypatch.setattr(doctor, name, core_ok)
    monkeypatch.setattr(doctor, "check_browser", lambda r: core_ok(r) or None)
    for name in ("check_ffmpeg", "check_hyperframes_cli", "check_headless_browser", "check_kokoro"):
        monkeypatch.setattr(doctor, name, optional_fail)
    assert doctor.main([]) == 0
    out = capsys.readouterr().out
    assert "FAIL  video thing" in out and "fix: install it" in out and "core PASS" in out
    out.encode("ascii")                                   # plain ASCII, for any console

    monkeypatch.setattr(doctor, "check_mcp", lambda r: r.add("core", False, "server", "start it"))
    assert doctor.main([]) == 1


def test_doctor_prints_the_engine_folder_the_build_skill_quotes():
    """The build skill said doctor prints "<engine> in the skills:"; a Sonnet builder found no such line."""
    out = subprocess.run([sys.executable, str(conftest.SCRIPTS / "doctor.py")], capture_output=True, text=True,
                         timeout=600).stdout
    second = out.splitlines()[1]
    assert second.startswith("  <engine> = ") and second.rstrip().endswith("system-lessons")
    skill = (conftest.PLUGIN / "skills" / "build" / "SKILL.md").read_text(encoding="utf-8")
    assert "`  <engine> = <folder>`" in skill
    r = doctor.Report()
    doctor.check_engine(r)
    assert r.items[0]["detail"].startswith("<engine> = ")
