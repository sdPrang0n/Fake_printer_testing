"""Shared test helpers: start a real fake printer process and query it over SNMP."""

from __future__ import annotations

import asyncio
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from pysnmp.hlapi.v3arch.asyncio import (
    CommunityData,
    ContextData,
    ObjectIdentity,
    ObjectType,
    SnmpEngine,
    UdpTransportTarget,
    bulk_cmd,
    get_cmd,
    next_cmd,
    set_cmd,
    walk_cmd,
)
from pysnmp.proto.rfc1902 import OctetString

SIM_DIR = Path(__file__).resolve().parents[1]
FAKE_PRINTER = SIM_DIR / "fake_printer.py"
HP_PROFILE = SIM_DIR / "profiles" / "hp_m404.yaml"
HOST = "127.0.0.1"


def free_udp_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind((HOST, 0))
        return s.getsockname()[1]


class SnmpClient:
    """A tiny synchronous wrapper around pysnmp's asyncio client API."""

    def __init__(self, port: int, community: str = "public", timeout: float = 1.0, retries: int = 1):
        self.port = port
        self.community = community
        self.timeout = timeout
        self.retries = retries

    async def _target(self):
        return await UdpTransportTarget.create((HOST, self.port), timeout=self.timeout, retries=self.retries)

    def _auth(self):
        return CommunityData(self.community, mpModel=1)  # mpModel=1 means SNMP v2c

    def get(self, *oids: str):
        """Return (error_indication, error_status, [(oid_str, value), ...])."""
        async def run():
            ei, es, _, vbs = await get_cmd(
                SnmpEngine(), self._auth(), await self._target(), ContextData(),
                *[ObjectType(ObjectIdentity(o)) for o in oids], lookupMib=False)
            return ei, es, [(str(n), v) for n, v in vbs]
        return asyncio.run(run())

    def get_value(self, oid: str):
        ei, es, vbs = self.get(oid)
        assert ei is None, f"no answer for {oid}: {ei}"
        assert int(es) == 0, f"SNMP error for {oid}: {es.prettyPrint()}"
        return vbs[0][1]

    def next(self, oid: str):
        async def run():
            ei, es, _, vbs = await next_cmd(
                SnmpEngine(), self._auth(), await self._target(), ContextData(),
                ObjectType(ObjectIdentity(oid)), lookupMib=False)
            return ei, es, [(str(n), v) for n, v in vbs]
        return asyncio.run(run())

    def bulk(self, non_repeaters: int, max_repetitions: int, *oids: str):
        async def run():
            ei, es, _, vbs = await bulk_cmd(
                SnmpEngine(), self._auth(), await self._target(), ContextData(),
                non_repeaters, max_repetitions,
                *[ObjectType(ObjectIdentity(o)) for o in oids], lookupMib=False)
            return ei, es, [(str(n), v) for n, v in vbs]
        return asyncio.run(run())

    def walk(self, oid: str) -> dict[str, object]:
        """Walk a subtree with GETNEXT. Returns {oid_str: value} in walk order."""
        async def run():
            out = {}
            async for ei, es, _, vbs in walk_cmd(
                    SnmpEngine(), self._auth(), await self._target(), ContextData(),
                    ObjectType(ObjectIdentity(oid)), lookupMib=False, lexicographicMode=False):
                assert ei is None, f"walk failed: {ei}"
                assert int(es) == 0, f"walk SNMP error: {es.prettyPrint()}"
                for n, v in vbs:
                    out[str(n)] = v
            return out
        return asyncio.run(run())

    def set_string(self, oid: str, text: str):
        async def run():
            ei, es, ei_idx, vbs = await set_cmd(
                SnmpEngine(), self._auth(), await self._target(), ContextData(),
                ObjectType(ObjectIdentity(oid), OctetString(text)), lookupMib=False)
            return ei, es, ei_idx
        return asyncio.run(run())


class RunningPrinter:
    def __init__(self, proc: subprocess.Popen, port: int, client: SnmpClient):
        self.proc = proc
        self.port = port
        self.client = client


def start_printer(profile: Path, port: int, extra_args: list[str] | None = None) -> subprocess.Popen:
    return subprocess.Popen(
        [sys.executable, str(FAKE_PRINTER), "--profile", str(profile),
         "--host", HOST, "--port", str(port), *(extra_args or [])],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def wait_until_answering(proc: subprocess.Popen, client: SnmpClient, deadline_s: float = 10.0) -> None:
    probe = SnmpClient(client.port, client.community, timeout=0.3, retries=0)
    end = time.monotonic() + deadline_s
    while time.monotonic() < end:
        if proc.poll() is not None:
            raise RuntimeError(f"fake printer exited early:\n{proc.stdout.read()}")
        ei, _, _ = probe.get("1.3.6.1.2.1.1.5.0")
        if ei is None:
            return
    raise RuntimeError("fake printer did not answer within the deadline")


def stop_printer(proc: subprocess.Popen) -> str:
    proc.terminate()
    try:
        out, _ = proc.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, _ = proc.communicate()
    return out


@pytest.fixture(scope="module")
def printer():
    """The HP M404 fake printer, running as its own process on a free port."""
    port = free_udp_port()
    proc = start_printer(HP_PROFILE, port)
    client = SnmpClient(port)
    try:
        wait_until_answering(proc, client)
        yield RunningPrinter(proc, port, client)
    finally:
        stop_printer(proc)


@pytest.fixture
def make_printer(tmp_path):
    """Start a fake printer from a custom profile dict. Stops it after the test."""
    import yaml
    started = []

    def _make(profile: dict) -> RunningPrinter:
        path = tmp_path / f"profile_{len(started)}.yaml"
        path.write_text(yaml.safe_dump(profile), encoding="utf-8")
        port = free_udp_port()
        proc = start_printer(path, port)
        started.append(proc)
        client = SnmpClient(port)
        wait_until_answering(proc, client)
        return RunningPrinter(proc, port, client)

    yield _make
    for proc in started:
        stop_printer(proc)
