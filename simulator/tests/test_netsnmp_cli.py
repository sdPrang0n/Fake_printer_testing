"""Cross-check with the real net-snmp tools (snmpget/snmpwalk), the same ones
an engineer would use. Skipped automatically if net-snmp is not installed."""

import re
import shutil
import subprocess

import pytest

pytestmark = pytest.mark.skipif(shutil.which("snmpwalk") is None,
                                reason="net-snmp (snmpwalk) not installed")


def run(*args):
    return subprocess.run(list(args), capture_output=True, text=True, timeout=15)


def test_snmpwalk_shows_hp_and_toner(printer):
    out = run("snmpwalk", "-v2c", "-c", "public", "-On", f"127.0.0.1:{printer.port}", "1.3.6.1")
    assert out.returncode == 0, out.stderr
    # net-snmp on Linux quotes STRING values; the snmpwalk bundled with macOS does not.
    assert re.search(r'\.1\.3\.6\.1\.2\.1\.1\.1\.0 = STRING: "?HP LaserJet Pro M404dn', out.stdout), out.stdout
    assert ".1.3.6.1.2.1.43.11.1.1.9.1.1 = INTEGER: 40" in out.stdout
    assert ".1.3.6.1.2.1.43.8.2.1.10.1.1 = INTEGER: 180" in out.stdout


def test_snmpget_status(printer):
    out = run("snmpget", "-v2c", "-c", "public", "-On", "-Oe", f"127.0.0.1:{printer.port}",
              "1.3.6.1.2.1.25.3.2.1.5.1", "1.3.6.1.2.1.25.3.5.1.1.1")
    assert out.returncode == 0, out.stderr
    assert ".1.3.6.1.2.1.25.3.2.1.5.1 = INTEGER: 2" in out.stdout
    assert ".1.3.6.1.2.1.25.3.5.1.1.1 = INTEGER: 3" in out.stdout


def test_snmpbulkwalk(printer):
    out = run("snmpbulkwalk", "-v2c", "-c", "public", "-On", f"127.0.0.1:{printer.port}",
              "1.3.6.1.2.1.43")
    assert out.returncode == 0, out.stderr
    rows = [l for l in out.stdout.splitlines()
            if l.startswith(".1.3.6.1.2.1.43.") and "No more variables" not in l]
    assert len(rows) == 12   # 1 serial + 5 tray columns + 6 toner columns
