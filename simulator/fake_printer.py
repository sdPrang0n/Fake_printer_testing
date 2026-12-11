#!/usr/bin/env python3
"""Fake printer: an SNMP v2c agent that pretends to be a network printer.

Step 1 of the Group A device simulator (Team 04, Fake Printer & IP Device Lab).

It reads a YAML "character sheet" (see profiles/hp_m404.yaml) and answers
SNMP GET, GETNEXT and GETBULK requests (so snmpget, snmpwalk and snmpbulkwalk
all work) with the values from that sheet, using the standard printer OIDs:

  RFC 1213 / SNMPv2-MIB   system group     sysDescr, sysObjectID, sysUpTime, ...
  RFC 2790 / HOST-RESOURCES-MIB            hrDeviceStatus, hrPrinterStatus, ...
  RFC 3805 / Printer-MIB v2                prtMarkerSuppliesLevel, prtInputCurrentLevel, ...

The agent is read-only: SET requests are refused with a notWritable error.

Usage:
    python fake_printer.py                       # HP M404 profile, 127.0.0.1:1161
    python fake_printer.py --host 0.0.0.0        # listen on every network card
    python fake_printer.py --profile profiles/hp_m404.yaml --port 1161
"""

from __future__ import annotations

import argparse
import asyncio
import bisect
import logging
import signal
import sys
import time
from pathlib import Path
from typing import Any, Callable

import yaml
from pyasn1.codec.ber import decoder, encoder
from pyasn1.error import PyAsn1Error
from pysnmp.proto import api

log = logging.getLogger("fake_printer")

DEFAULT_PROFILE = Path(__file__).resolve().parent / "profiles" / "hp_m404.yaml"

# SNMP v2c message/PDU helpers from pysnmp's low-level protocol API
V2C = api.PROTOCOL_MODULES[api.SNMP_VERSION_2C]

# ---------------------------------------------------------------------------
# OIDs (numbers only, so no MIB files are needed at run time)
# ---------------------------------------------------------------------------
SYSTEM = (1, 3, 6, 1, 2, 1, 1)                      # SNMPv2-MIB::system
HR_DEVICE_ENTRY = (1, 3, 6, 1, 2, 1, 25, 3, 2, 1)   # HOST-RESOURCES-MIB::hrDeviceEntry
HR_PRINTER_ENTRY = (1, 3, 6, 1, 2, 1, 25, 3, 5, 1)  # HOST-RESOURCES-MIB::hrPrinterEntry
HR_DEVICE_PRINTER = (1, 3, 6, 1, 2, 1, 25, 3, 1, 5) # HOST-RESOURCES-TYPES::hrDevicePrinter
PRT_GENERAL_ENTRY = (1, 3, 6, 1, 2, 1, 43, 5, 1, 1) # Printer-MIB::prtGeneralEntry
PRT_INPUT_ENTRY = (1, 3, 6, 1, 2, 1, 43, 8, 2, 1)   # Printer-MIB::prtInputEntry
PRT_SUPPLIES_ENTRY = (1, 3, 6, 1, 2, 1, 43, 11, 1, 1)  # Printer-MIB::prtMarkerSuppliesEntry

# The printer is device number 1 in hrDeviceTable; Printer-MIB tables are
# indexed by (hrDeviceIndex, row number).
HR_DEVICE_INDEX = 1

# status in the profile -> (hrDeviceStatus, hrPrinterStatus)
#   hrDeviceStatus:  1 unknown, 2 running, 3 warning, 4 testing, 5 down
#   hrPrinterStatus: 1 other, 2 unknown, 3 idle, 4 printing, 5 warmup
STATUS_MAP = {
    "idle": (2, 3),
    "printing": (2, 4),
    "warmup": (2, 5),
    "warning": (3, 3),
    "down": (5, 1),
}

# Printer-MIB enumeration values used below
SUPPLY_CLASS_CONSUMED = 3   # prtMarkerSuppliesClass: supplyThatIsConsumed
SUPPLY_TYPE_TONER = 3       # prtMarkerSuppliesType: toner
SUPPLY_UNIT_PERCENT = 19    # prtMarkerSuppliesSupplyUnit: percent
INPUT_TYPE_SHEET_FEED = 4   # prtInputType: sheetFeedAutoNonRemovableTray
INPUT_UNIT_SHEETS = 8       # prtInputCapacityUnit: sheets

Oid = tuple[int, ...]
ValueFn = Callable[[], Any]


class ProfileError(ValueError):
    """The YAML profile is missing something or has a bad value."""


# ---------------------------------------------------------------------------
# Profile loading
# ---------------------------------------------------------------------------
def _require(mapping: dict, key: str, where: str) -> Any:
    if not isinstance(mapping, dict) or key not in mapping:
        raise ProfileError(f"missing '{key}' in {where}")
    return mapping[key]


def _int_in_range(value: Any, low: int, high: int, what: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ProfileError(f"{what} must be a whole number, got {value!r}")
    if not low <= value <= high:
        raise ProfileError(f"{what} must be between {low} and {high}, got {value}")
    return value


def parse_oid(text: str, what: str) -> Oid:
    try:
        parts = tuple(int(p) for p in str(text).strip(".").split("."))
    except ValueError:
        raise ProfileError(f"{what} is not a numeric OID: {text!r}") from None
    if len(parts) < 2:
        raise ProfileError(f"{what} is too short to be an OID: {text!r}")
    return parts


def validate_profile(profile: Any) -> dict:
    """Check a loaded profile and return it. Raises ProfileError on problems."""
    if not isinstance(profile, dict):
        raise ProfileError("profile must be a YAML mapping")

    device = _require(profile, "device", "profile")
    for key in ("sys_descr", "sys_object_id", "name", "model", "serial_number"):
        _require(device, key, "device")
    parse_oid(device["sys_object_id"], "device.sys_object_id")

    status = _require(profile, "status", "profile")
    if status not in STATUS_MAP:
        raise ProfileError(f"status must be one of {sorted(STATUS_MAP)}, got {status!r}")

    supplies = _require(profile, "supplies", "profile")
    if not isinstance(supplies, list) or not supplies:
        raise ProfileError("supplies must be a non-empty list")
    for i, supply in enumerate(supplies, start=1):
        _require(supply, "description", f"supplies[{i}]")
        _int_in_range(_require(supply, "level_percent", f"supplies[{i}]"),
                      0, 100, f"supplies[{i}].level_percent")

    trays = _require(profile, "input_trays", "profile")
    if not isinstance(trays, list) or not trays:
        raise ProfileError("input_trays must be a non-empty list")
    for i, tray in enumerate(trays, start=1):
        _require(tray, "name", f"input_trays[{i}]")
        max_sheets = _int_in_range(_require(tray, "max_sheets", f"input_trays[{i}]"),
                                   1, 100_000, f"input_trays[{i}].max_sheets")
        _int_in_range(_require(tray, "current_sheets", f"input_trays[{i}]"),
                      0, max_sheets, f"input_trays[{i}].current_sheets")

    snmp = profile.get("snmp") or {}
    if not isinstance(snmp, dict):
        raise ProfileError("snmp must be a mapping")
    if "port" in snmp:
        _int_in_range(snmp["port"], 1, 65535, "snmp.port")
    return profile


def load_profile(path: str | Path) -> dict:
    with open(path, encoding="utf-8") as fh:
        return validate_profile(yaml.safe_load(fh))


# ---------------------------------------------------------------------------
# The fake printer's MIB: a sorted table of OID -> value
# ---------------------------------------------------------------------------
class PrinterMib:
    """Every OID the printer answers, kept in lexicographic (walk) order."""

    def __init__(self, profile: dict, start_time: float | None = None):
        self.profile = profile
        self.start_time = time.monotonic() if start_time is None else start_time
        self._values: dict[Oid, ValueFn] = {}
        self._build()
        self._oids: list[Oid] = sorted(self._values)

    # -- helpers ----------------------------------------------------------
    def _add(self, oid: Oid, fn: ValueFn) -> None:
        if oid in self._values:
            raise RuntimeError(f"duplicate OID {oid}")
        self._values[oid] = fn

    def _const(self, oid: Oid, value: Any) -> None:
        self._add(oid, lambda: value)

    def uptime_ticks(self) -> int:
        """Hundredths of a second since the printer 'powered on'."""
        return int((time.monotonic() - self.start_time) * 100) % (2**32)

    # -- table ------------------------------------------------------------
    def _build(self) -> None:
        p = self.profile
        dev = p["device"]
        S = V2C  # SNMP data types (OctetString, Integer, TimeTicks, ...)

        # RFC 1213 system group
        self._const(SYSTEM + (1, 0), S.OctetString(dev["sys_descr"]))                 # sysDescr
        self._const(SYSTEM + (2, 0), S.ObjectIdentifier(parse_oid(dev["sys_object_id"], "")))  # sysObjectID
        self._add(SYSTEM + (3, 0), lambda: S.TimeTicks(self.uptime_ticks()))            # sysUpTime
        self._const(SYSTEM + (4, 0), S.OctetString(dev.get("contact", "")))            # sysContact
        self._const(SYSTEM + (5, 0), S.OctetString(dev["name"]))                       # sysName
        self._const(SYSTEM + (6, 0), S.OctetString(dev.get("location", "")))           # sysLocation
        self._const(SYSTEM + (7, 0), S.Integer(72))                                    # sysServices (app + transport)

        # RFC 2790 hrDeviceTable row for the printer
        dev_status, printer_status = STATUS_MAP[p["status"]]
        idx = (HR_DEVICE_INDEX,)
        self._const(HR_DEVICE_ENTRY + (1,) + idx, S.Integer(HR_DEVICE_INDEX))          # hrDeviceIndex
        self._const(HR_DEVICE_ENTRY + (2,) + idx, S.ObjectIdentifier(HR_DEVICE_PRINTER))  # hrDeviceType
        self._const(HR_DEVICE_ENTRY + (3,) + idx,
                    S.OctetString(dev["model"]))  # hrDeviceDescr
        self._const(HR_DEVICE_ENTRY + (5,) + idx, S.Integer(dev_status))               # hrDeviceStatus

        # RFC 2790 hrPrinterTable
        self._const(HR_PRINTER_ENTRY + (1,) + idx, S.Integer(printer_status))          # hrPrinterStatus
        # hrPrinterDetectedErrorState: bit string, all zero = no errors (faults come in Step 3)
        self._const(HR_PRINTER_ENTRY + (2,) + idx, S.OctetString(b"\x00"))

        # RFC 3805 prtGeneralSerialNumber
        self._const(PRT_GENERAL_ENTRY + (17,) + idx, S.OctetString(dev["serial_number"]))

        # RFC 3805 prtInputTable (paper trays)
        for row, tray in enumerate(p["input_trays"], start=1):
            i = idx + (row,)
            self._const(PRT_INPUT_ENTRY + (2,) + i, S.Integer(INPUT_TYPE_SHEET_FEED))  # prtInputType
            self._const(PRT_INPUT_ENTRY + (8,) + i, S.Integer(INPUT_UNIT_SHEETS))      # prtInputCapacityUnit
            self._const(PRT_INPUT_ENTRY + (9,) + i, S.Integer(tray["max_sheets"]))     # prtInputMaxCapacity
            self._const(PRT_INPUT_ENTRY + (10,) + i, S.Integer(tray["current_sheets"]))  # prtInputCurrentLevel
            self._const(PRT_INPUT_ENTRY + (13,) + i, S.OctetString(tray["name"]))      # prtInputName

        # RFC 3805 prtMarkerSuppliesTable (toner)
        for row, supply in enumerate(p["supplies"], start=1):
            i = idx + (row,)
            self._const(PRT_SUPPLIES_ENTRY + (4,) + i, S.Integer(SUPPLY_CLASS_CONSUMED))  # prtMarkerSuppliesClass
            self._const(PRT_SUPPLIES_ENTRY + (5,) + i, S.Integer(SUPPLY_TYPE_TONER))      # prtMarkerSuppliesType
            self._const(PRT_SUPPLIES_ENTRY + (6,) + i, S.OctetString(supply["description"]))  # ...Description
            self._const(PRT_SUPPLIES_ENTRY + (7,) + i, S.Integer(SUPPLY_UNIT_PERCENT))    # ...SupplyUnit
            self._const(PRT_SUPPLIES_ENTRY + (8,) + i, S.Integer(100))                    # ...MaxCapacity
            self._const(PRT_SUPPLIES_ENTRY + (9,) + i, S.Integer(supply["level_percent"]))  # ...Level

    # -- lookups ----------------------------------------------------------
    def oids(self) -> list[Oid]:
        return list(self._oids)

    def get(self, oid: Oid) -> Any:
        """Value for an exact OID (SNMP GET)."""
        fn = self._values.get(oid)
        if fn is not None:
            return fn()
        # Known object but wrong instance -> noSuchInstance, otherwise noSuchObject
        if any(known[: len(oid) - 1] == oid[:-1] for known in self._oids if len(oid) > 1):
            return V2C.NoSuchInstance("")
        return V2C.NoSuchObject("")

    def get_next(self, oid: Oid) -> tuple[Oid, Any]:
        """First OID strictly after `oid` (SNMP GETNEXT). Used by walks."""
        pos = bisect.bisect_right(self._oids, oid)
        if pos >= len(self._oids):
            return oid, V2C.EndOfMibView("")
        nxt = self._oids[pos]
        return nxt, self._values[nxt]()


# ---------------------------------------------------------------------------
# SNMP v2c request handling
# ---------------------------------------------------------------------------
class SnmpResponder:
    """Turns raw SNMP request bytes into raw SNMP response bytes."""

    MAX_BULK_REPETITIONS = 64  # cap so one request can't ask for a huge reply

    def __init__(self, mib: PrinterMib, community: str):
        self.mib = mib
        self.community = community

    def handle(self, data: bytes, peer: Any = None) -> bytes | None:
        """Return the encoded response, or None to stay silent (like a real agent
        does for a wrong community, wrong version or garbage)."""
        try:
            if api.decodeMessageVersion(data) != api.SNMP_VERSION_2C:
                log.debug("ignoring non-v2c message from %s", peer)
                return None
            req_msg, _ = decoder.decode(data, asn1Spec=V2C.Message())
        except (PyAsn1Error, ValueError, TypeError, KeyError) as exc:
            log.debug("ignoring undecodable packet from %s: %s", peer, exc)
            return None

        community = str(V2C.apiMessage.get_community(req_msg))
        if community != self.community:
            log.info("wrong community %r from %s, ignoring", community, peer)
            return None

        req_pdu = V2C.apiMessage.get_pdu(req_msg)
        rsp_msg = V2C.apiMessage.get_response(req_msg)
        rsp_pdu = V2C.apiMessage.get_pdu(rsp_msg)
        oids = [tuple(oid) for oid, _ in V2C.apiPDU.get_varbinds(req_pdu)]

        if req_pdu.isSameTypeWith(V2C.GetRequestPDU()):
            kind = "GET"
            varbinds = [(oid, self.mib.get(oid)) for oid in oids]
        elif req_pdu.isSameTypeWith(V2C.GetNextRequestPDU()):
            kind = "GETNEXT"
            varbinds = [self.mib.get_next(oid) for oid in oids]
        elif req_pdu.isSameTypeWith(V2C.GetBulkRequestPDU()):
            kind = "GETBULK"
            varbinds = self._bulk(req_pdu, oids)
        elif req_pdu.isSameTypeWith(V2C.SetRequestPDU()):
            kind = "SET"
            # Read-only printer: refuse with notWritable(17) on the first varbind
            varbinds = list(V2C.apiPDU.get_varbinds(req_pdu))
            V2C.apiPDU.set_error_status(rsp_pdu, 17)
            V2C.apiPDU.set_error_index(rsp_pdu, 1)
        else:
            log.debug("ignoring unsupported PDU from %s", peer)
            return None

        V2C.apiPDU.set_varbinds(rsp_pdu, varbinds)
        log.info("%s from %s: %d OID(s)", kind, peer, len(oids))
        return encoder.encode(rsp_msg)

    def _bulk(self, pdu: Any, oids: list[Oid]) -> list[tuple[Oid, Any]]:
        non_rep = max(0, int(V2C.apiBulkPDU.get_non_repeaters(pdu)))
        max_rep = max(0, min(int(V2C.apiBulkPDU.get_max_repetitions(pdu)),
                             self.MAX_BULK_REPETITIONS))
        non_rep = min(non_rep, len(oids))
        out = [self.mib.get_next(oid) for oid in oids[:non_rep]]
        cursors = list(oids[non_rep:])
        for _ in range(max_rep if cursors else 0):
            row = [self.mib.get_next(oid) for oid in cursors]
            out.extend(row)
            cursors = [oid for oid, _ in row]
            if all(isinstance(val, V2C.EndOfMibView) for _, val in row):
                break
        return out


class _UdpProtocol(asyncio.DatagramProtocol):
    def __init__(self, responder: SnmpResponder):
        self.responder = responder
        self.transport: asyncio.DatagramTransport | None = None

    def connection_made(self, transport):  # type: ignore[override]
        self.transport = transport

    def datagram_received(self, data, addr):  # type: ignore[override]
        try:
            reply = self.responder.handle(data, addr)
        except Exception:  # never let one bad packet kill the printer
            log.exception("error handling request from %s", addr)
            return
        if reply is not None and self.transport is not None:
            self.transport.sendto(reply, addr)


async def serve(profile: dict, host: str, port: int, community: str) -> None:
    mib = PrinterMib(profile)
    responder = SnmpResponder(mib, community)
    loop = asyncio.get_running_loop()
    transport, _ = await loop.create_datagram_endpoint(
        lambda: _UdpProtocol(responder), local_addr=(host, port))
    dev = profile["device"]
    toner = profile["supplies"][0]["level_percent"]
    print(f"Fake printer '{dev['name']}' ({dev['model']}) listening on "
          f"udp://{host}:{port}, community '{community}', status {profile['status']}, "
          f"toner {toner}%. Press Ctrl+C to stop.", flush=True)

    stop = asyncio.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop.set)
        except (NotImplementedError, RuntimeError):  # Windows
            pass
    try:
        await stop.wait()
    finally:
        transport.close()
        print("Fake printer stopped.", flush=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Fake SNMP v2c printer (Group A, Step 1)")
    ap.add_argument("--profile", default=str(DEFAULT_PROFILE), help="YAML printer profile")
    ap.add_argument("--host", default="127.0.0.1",
                    help="address to listen on (default 127.0.0.1; use 0.0.0.0 for all)")
    ap.add_argument("--port", type=int, help="UDP port (default: profile snmp.port or 1161)")
    ap.add_argument("--community", help="read community (default: profile snmp.community or 'public')")
    ap.add_argument("-v", "--verbose", action="store_true", help="log every request")
    args = ap.parse_args(argv)

    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING,
                        format="%(asctime)s %(levelname)s %(message)s")
    try:
        profile = load_profile(args.profile)
    except (OSError, yaml.YAMLError, ProfileError) as exc:
        print(f"Cannot load profile {args.profile}: {exc}", file=sys.stderr)
        return 2

    snmp = profile.get("snmp") or {}
    port = args.port if args.port is not None else snmp.get("port", 1161)
    community = args.community or snmp.get("community", "public")
    try:
        asyncio.run(serve(profile, args.host, port, community))
    except OSError as exc:
        print(f"Cannot listen on {args.host}:{port}: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
