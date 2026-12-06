"""End-to-end: start the fake printer as a real process and ask it real SNMP questions."""

import copy
import time

import yaml
from pysnmp.proto import rfc1905

from conftest import HP_PROFILE, SnmpClient

# OIDs under test
SYS_DESCR = "1.3.6.1.2.1.1.1.0"
SYS_OBJECT_ID = "1.3.6.1.2.1.1.2.0"
SYS_UPTIME = "1.3.6.1.2.1.1.3.0"
SYS_NAME = "1.3.6.1.2.1.1.5.0"
HR_DEVICE_TYPE = "1.3.6.1.2.1.25.3.2.1.2.1"
HR_DEVICE_STATUS = "1.3.6.1.2.1.25.3.2.1.5.1"
HR_PRINTER_STATUS = "1.3.6.1.2.1.25.3.5.1.1.1"
HR_PRINTER_ERRORS = "1.3.6.1.2.1.25.3.5.1.2.1"
PRT_SERIAL = "1.3.6.1.2.1.43.5.1.1.17.1"
SUPPLY_DESCR = "1.3.6.1.2.1.43.11.1.1.6.1.1"
SUPPLY_UNIT = "1.3.6.1.2.1.43.11.1.1.7.1.1"
SUPPLY_MAX = "1.3.6.1.2.1.43.11.1.1.8.1.1"
SUPPLY_LEVEL = "1.3.6.1.2.1.43.11.1.1.9.1.1"
INPUT_MAX = "1.3.6.1.2.1.43.8.2.1.9.1.1"
INPUT_LEVEL = "1.3.6.1.2.1.43.8.2.1.10.1.1"
INPUT_NAME = "1.3.6.1.2.1.43.8.2.1.13.1.1"


# ---- GET: each question from the Step 1 plan ----------------------------
def test_sys_descr(printer):
    assert str(printer.client.get_value(SYS_DESCR)) == \
        "HP LaserJet Pro M404dn, FW 002.2149A, SN PHBQA12345"


def test_sys_object_id_is_hp(printer):
    assert str(printer.client.get_value(SYS_OBJECT_ID)) == "1.3.6.1.4.1.11.2.3.9.1"


def test_sys_name(printer):
    assert str(printer.client.get_value(SYS_NAME)) == "LAB-PRN-01"


def test_sys_uptime_counts_up(printer):
    first = int(printer.client.get_value(SYS_UPTIME))
    time.sleep(0.3)
    second = int(printer.client.get_value(SYS_UPTIME))
    assert second > first >= 0
    assert 20 <= second - first <= 200   # TimeTicks are hundredths of a second


def test_device_is_a_printer_and_running(printer):
    assert str(printer.client.get_value(HR_DEVICE_TYPE)) == "1.3.6.1.2.1.25.3.1.5"  # hrDevicePrinter
    assert int(printer.client.get_value(HR_DEVICE_STATUS)) == 2   # running


def test_printer_status_idle_no_errors(printer):
    assert int(printer.client.get_value(HR_PRINTER_STATUS)) == 3  # idle
    assert bytes(printer.client.get_value(HR_PRINTER_ERRORS)) == b"\x00"


def test_toner_40_percent(printer):
    assert int(printer.client.get_value(SUPPLY_LEVEL)) == 40
    assert int(printer.client.get_value(SUPPLY_MAX)) == 100
    assert int(printer.client.get_value(SUPPLY_UNIT)) == 19      # percent
    assert "HP 58A" in str(printer.client.get_value(SUPPLY_DESCR))


def test_paper_tray(printer):
    assert int(printer.client.get_value(INPUT_LEVEL)) == 180
    assert int(printer.client.get_value(INPUT_MAX)) == 250
    assert str(printer.client.get_value(INPUT_NAME)) == "Tray 2"


def test_serial_number(printer):
    assert str(printer.client.get_value(PRT_SERIAL)) == "PHBQA12345"


def test_get_many_in_one_request(printer):
    ei, es, vbs = printer.client.get(SYS_NAME, SUPPLY_LEVEL, INPUT_LEVEL)
    assert ei is None and int(es) == 0
    assert [(o, str(v)) for o, v in vbs] == [
        (SYS_NAME, "LAB-PRN-01"), (SUPPLY_LEVEL, "40"), (INPUT_LEVEL, "180")]


# ---- unknown OIDs ------------------------------------------------------
def test_unknown_object(printer):
    _, es, vbs = printer.client.get("1.3.6.1.2.1.99.0")
    assert int(es) == 0
    assert vbs[0][1].isSameTypeWith(rfc1905.noSuchObject)


def test_unknown_instance(printer):
    _, es, vbs = printer.client.get("1.3.6.1.2.1.1.5.7")
    assert int(es) == 0
    assert vbs[0][1].isSameTypeWith(rfc1905.noSuchInstance)


# ---- WALK / GETNEXT / GETBULK -------------------------------------------
def test_walk_system_group(printer):
    walked = printer.client.walk("1.3.6.1.2.1.1")
    assert list(walked) == [f"1.3.6.1.2.1.1.{n}.0" for n in range(1, 8)]


def test_walk_supplies_table(printer):
    walked = printer.client.walk("1.3.6.1.2.1.43.11.1.1")
    assert {k: str(v) for k, v in walked.items()} == {
        "1.3.6.1.2.1.43.11.1.1.4.1.1": "3",
        "1.3.6.1.2.1.43.11.1.1.5.1.1": "3",
        "1.3.6.1.2.1.43.11.1.1.6.1.1": "Black Toner Cartridge HP 58A (CF258A)",
        "1.3.6.1.2.1.43.11.1.1.7.1.1": "19",
        "1.3.6.1.2.1.43.11.1.1.8.1.1": "100",
        "1.3.6.1.2.1.43.11.1.1.9.1.1": "40",
    }


def test_full_walk_is_in_order_and_complete(printer):
    walked = list(printer.client.walk("1.3.6.1"))
    as_tuples = [tuple(int(x) for x in o.split(".")) for o in walked]
    assert as_tuples == sorted(as_tuples)
    for needed in (SYS_DESCR, SYS_UPTIME, SYS_NAME, HR_DEVICE_STATUS,
                   HR_PRINTER_STATUS, SUPPLY_LEVEL, INPUT_LEVEL):
        assert needed in walked
    assert len(walked) == 25


def test_getnext_past_the_end(printer):
    _, es, vbs = printer.client.next(SUPPLY_LEVEL)   # last OID the printer has
    assert int(es) == 0
    assert vbs[0][1].isSameTypeWith(rfc1905.endOfMibView)


def test_getbulk(printer):
    ei, es, vbs = printer.client.bulk(1, 3, SYS_NAME, "1.3.6.1.2.1.43.11.1.1.8")
    assert ei is None and int(es) == 0
    assert [o for o, _ in vbs] == [
        "1.3.6.1.2.1.1.6.0",                 # non-repeater: next after sysName
        "1.3.6.1.2.1.43.11.1.1.8.1.1",       # repeater x3
        SUPPLY_LEVEL,
        SUPPLY_LEVEL,                        # endOfMibView repeats the last OID
    ]
    assert vbs[-1][1].isSameTypeWith(rfc1905.endOfMibView)


# ---- security and read-only behaviour -----------------------------------
def test_wrong_community_gets_no_answer(printer):
    ei, _, _ = SnmpClient(printer.port, community="private", timeout=0.5, retries=0).get(SYS_NAME)
    assert ei is not None and "timeout" in str(ei).lower()


def test_set_is_refused(printer):
    ei, es, idx = printer.client.set_string(SYS_NAME, "hacked")
    assert ei is None
    assert es.prettyPrint() == "notWritable" and int(idx) == 1
    assert str(printer.client.get_value(SYS_NAME)) == "LAB-PRN-01"


def test_garbage_packet_does_not_crash(printer):
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.sendto(b"\x30\x03\x02\x01\x07not-snmp", ("127.0.0.1", printer.port))
    assert str(printer.client.get_value(SYS_NAME)) == "LAB-PRN-01"
    assert printer.proc.poll() is None


# ---- the profile really drives the answers -------------------------------
def test_profile_changes_the_answers(make_printer):
    profile = yaml.safe_load(HP_PROFILE.read_text(encoding="utf-8"))
    custom = copy.deepcopy(profile)
    custom["status"] = "down"
    custom["supplies"][0]["level_percent"] = 5
    custom["input_trays"][0]["current_sheets"] = 0
    custom["device"]["name"] = "LAB-PRN-99"
    p = make_printer(custom)
    assert str(p.client.get_value(SYS_NAME)) == "LAB-PRN-99"
    assert int(p.client.get_value(HR_DEVICE_STATUS)) == 5    # down
    assert int(p.client.get_value(HR_PRINTER_STATUS)) == 1   # other
    assert int(p.client.get_value(SUPPLY_LEVEL)) == 5
    assert int(p.client.get_value(INPUT_LEVEL)) == 0
