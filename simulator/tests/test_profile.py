"""Profile loading and validation (no network needed)."""

import copy
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fake_printer as fp  # noqa: E402

from conftest import HP_PROFILE  # noqa: E402


@pytest.fixture
def good():
    return yaml.safe_load(HP_PROFILE.read_text(encoding="utf-8"))


def test_hp_profile_loads():
    p = fp.load_profile(HP_PROFILE)
    assert p["device"]["model"] == "HP LaserJet Pro M404dn"
    assert p["supplies"][0]["level_percent"] == 40
    assert p["input_trays"][0]["current_sheets"] == 180
    assert p["status"] == "idle"
    assert p["snmp"] == {"community": "public", "port": 1161}


@pytest.mark.parametrize("mutate, message", [
    (lambda p: p.pop("device"), "missing 'device'"),
    (lambda p: p["device"].pop("sys_descr"), "missing 'sys_descr'"),
    (lambda p: p["device"].update(sys_object_id="not.an.oid"), "not a numeric OID"),
    (lambda p: p.update(status="on-fire"), "status must be one of"),
    (lambda p: p.update(supplies=[]), "supplies must be a non-empty list"),
    (lambda p: p["supplies"][0].update(level_percent=101), "between 0 and 100"),
    (lambda p: p["supplies"][0].update(level_percent=-1), "between 0 and 100"),
    (lambda p: p["supplies"][0].update(level_percent="40"), "whole number"),
    (lambda p: p["input_trays"][0].update(current_sheets=999), "between 0 and 250"),
    (lambda p: p["input_trays"][0].update(max_sheets=0), "between 1 and"),
    (lambda p: p.update(input_trays=None), "input_trays must be a non-empty list"),
    (lambda p: p["snmp"].update(port=70000), "snmp.port"),
])
def test_bad_profiles_are_rejected(good, mutate, message):
    bad = copy.deepcopy(good)
    mutate(bad)
    with pytest.raises(fp.ProfileError, match=message):
        fp.validate_profile(bad)


def test_non_mapping_profile_rejected():
    with pytest.raises(fp.ProfileError):
        fp.validate_profile(["not", "a", "mapping"])


def test_mib_is_sorted_and_unique(good):
    mib = fp.PrinterMib(fp.validate_profile(good))
    oids = mib.oids()
    assert oids == sorted(oids)
    assert len(oids) == len(set(oids))


def test_every_status_maps_to_valid_codes():
    for status, (dev, prt) in fp.STATUS_MAP.items():
        assert dev in {1, 2, 3, 4, 5}, status   # hrDeviceStatus enum
        assert prt in {1, 2, 3, 4, 5}, status   # hrPrinterStatus enum


def test_cli_rejects_bad_profile(tmp_path, capsys):
    bad = tmp_path / "bad.yaml"
    bad.write_text("status: idle\n", encoding="utf-8")
    assert fp.main(["--profile", str(bad)]) == 2
    assert "missing 'device'" in capsys.readouterr().err
