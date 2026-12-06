# Fake Printer Simulator (Group A)

A Python program that **pretends to be a network printer**. Any SNMP tool
(`snmpget`, `snmpwalk`, PRTG, a monitoring script, the Systematech diagnostic
tool) can ask it questions and gets the same answers a real HP LaserJet would
give: model, uptime, status, toner level and paper level.

**Step 1 scope:** one printer, SNMP v2c, read-only, GET / GETNEXT / GETBULK
(so `snmpget`, `snmpwalk` and `snmpbulkwalk` all work).
Not yet: print port 9100, fault injection, several printers, Docker (Steps 2–5).

## Quick start (3 commands)

Run these from the repository root, on macOS, Linux or Windows (tested with Python 3.13).

```bash
# 1. Install (inside a virtual environment)
python3 -m venv .venv && source .venv/bin/activate && pip install -r simulator/requirements.txt

# 2. Run the fake printer (leave this terminal open)
python simulator/fake_printer.py

# 3. In a second terminal, ask it questions
snmpwalk -v2c -c public 127.0.0.1:1161 1.3.6.1
```

On Windows, step 1 is `py -m venv .venv`, then `.venv\Scripts\activate`, then
`pip install -r simulator\requirements.txt`. `snmpwalk` comes with macOS. On
Ubuntu, install it with `sudo apt install snmp`.

You should see something like:

```
SNMPv2-MIB::sysDescr.0 = STRING: HP LaserJet Pro M404dn, FW 002.2149A, SN PHBQA12345
SNMPv2-MIB::sysName.0 = STRING: LAB-PRN-01
...
iso.3.6.1.2.1.43.11.1.1.9.1.1 = INTEGER: 40      <- toner 40 %
```

To run the automatic tests (they start their own printer, so step 2 is not needed):

```bash
python -m pytest simulator/tests -v
```

## Options

| Option | Default | Meaning |
| --- | --- | --- |
| `--profile` | `profiles/hp_m404.yaml` | which printer "character sheet" to load |
| `--host` | `127.0.0.1` | address to listen on. Use `0.0.0.0` to let other machines query it |
| `--port` | profile `snmp.port` (1161) | UDP port. Real printers use 161, which needs admin/root |
| `--community` | profile `snmp.community` (`public`) | SNMP read community. A wrong one gets no reply |
| `-v` | off | log every request |

## What it answers

| Question | OID | HP M404 profile answer | Standard |
| --- | --- | --- | --- |
| sysDescr | `1.3.6.1.2.1.1.1.0` | `HP LaserJet Pro M404dn, FW 002.2149A, SN PHBQA12345` | RFC 1213 |
| sysObjectID | `1.3.6.1.2.1.1.2.0` | `1.3.6.1.4.1.11.2.3.9.1` (HP) | RFC 1213 |
| sysUpTime | `1.3.6.1.2.1.1.3.0` | time since start, in 1/100 s | RFC 1213 |
| sysContact / sysName / sysLocation | `1.3.6.1.2.1.1.4–6.0` | from profile | RFC 1213 |
| hrDeviceType | `1.3.6.1.2.1.25.3.2.1.2.1` | `hrDevicePrinter` | RFC 2790 |
| hrDeviceStatus | `1.3.6.1.2.1.25.3.2.1.5.1` | `2` running | RFC 2790 |
| hrPrinterStatus | `1.3.6.1.2.1.25.3.5.1.1.1` | `3` idle | RFC 2790 |
| hrPrinterDetectedErrorState | `1.3.6.1.2.1.25.3.5.1.2.1` | `00` (no errors) | RFC 2790 |
| prtGeneralSerialNumber | `1.3.6.1.2.1.43.5.1.1.17.1` | `PHBQA12345` | RFC 3805 |
| prtInputMaxCapacity / CurrentLevel | `1.3.6.1.2.1.43.8.2.1.9/10.1.1` | `250` / `180` sheets | RFC 3805 |
| prtMarkerSuppliesDescription | `1.3.6.1.2.1.43.11.1.1.6.1.1` | `Black Toner Cartridge HP 58A (CF258A)` | RFC 3805 |
| prtMarkerSuppliesMaxCapacity / Level | `1.3.6.1.2.1.43.11.1.1.8/9.1.1` | `100` / `40` (percent) | RFC 3805 |

Unknown OIDs return `noSuchObject` / `noSuchInstance`, the end of the tree
returns `endOfMibView`, and SET requests are refused with `notWritable`, the
same way a real read-only agent behaves.

## Change the printer

Edit `profiles/hp_m404.yaml` (or copy it to a new file and pass `--profile`),
then restart the simulator. For example, set `level_percent: 5` and
`status: warning` to show a nearly-empty toner. The program checks the file
when it starts and tells you exactly what is wrong (for example
`supplies[1].level_percent must be between 0 and 100, got 120`).

Allowed `status` values: `idle`, `printing`, `warmup`, `warning`, `down`.

## Files

```
simulator/
  fake_printer.py        the SNMP agent (profile loader, OID table, v2c responder)
  profiles/hp_m404.yaml  the HP LaserJet Pro M404dn character sheet
  requirements.txt       pysnmp, PyYAML, pytest
  tests/                 automatic tests that start the printer and query it over real SNMP
```
