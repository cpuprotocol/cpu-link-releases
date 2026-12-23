"""Independent, read-only CPU Link checks over MCP stdio. Python standard library only."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import platform
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

PROTOCOL = "2025-06-18"
BOOK = "lighter_get_order_book"
REQUIREMENTS = "lighter_get_order_requirements"
COLLATERAL = {"mainnet": "USDC", "testnet": "USDC", "robinhood": "USDG"}
FRAME_LIMIT = 8 * 1024 * 1024
TIMEOUT = 30


class CheckError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise CheckError(message)


class StdioClient:
    def __init__(self, process):
        self.process = process
        self.request_id = 0

    def send(self, message):
        frame = json.dumps({"jsonrpc": "2.0", **message}, separators=(",", ":"))
        self.process.stdin.write(frame.encode("utf-8") + b"\n")

    async def batch(self, method, parameters, *, timeout=TIMEOUT):
        pending = {}
        responses = {}
        started = monotonic()
        for params in parameters:
            self.request_id += 1
            pending[self.request_id] = len(pending)
            self.send({"id": self.request_id, "method": method, "params": params})
        async with asyncio.timeout(timeout):
            await self.process.stdin.drain()
            while pending:
                line = await self.process.stdout.readline()
                require(line, "Server closed stdout before replying.")
                try:
                    frame = json.loads(line)
                except ValueError as exc:
                    raise CheckError("Server wrote non-JSON output to stdout.") from exc
                require(isinstance(frame, dict) and frame.get("jsonrpc") == "2.0",
                        "Invalid JSON-RPC response.")
                if "id" not in frame:
                    require(isinstance(frame.get("method"), str), "Malformed MCP notification.")
                    continue
                request_id = frame["id"]
                require(type(request_id) is int and request_id in pending,
                        "Server returned an unexpected or duplicate request ID.")
                row = pending.pop(request_id)
                responses[row] = {
                    "message": frame,
                    "elapsed_ms": round((monotonic() - started) * 1000, 1),
                    "wire_bytes": len(line),
                }
        return [responses[index] for index in range(len(responses))]

    async def result(self, method, params, *, timeout=TIMEOUT):
        response, = await self.batch(method, [params], timeout=timeout)
        frame = response["message"]
        require(isinstance(frame.get("result"), dict), f"{method} did not succeed.")
        return frame["result"]


def tool(name, **arguments):
    return {"name": name, "arguments": arguments}


def positive(value, field):
    try:
        number = Decimal(str(value))
    except InvalidOperation as exc:
        raise CheckError(f"Invalid numeric {field}.") from exc
    require(number.is_finite() and number > 0, f"Expected positive {field}.")
    return number


def completed(result):
    require(isinstance(result, dict) and result.get("isError") is not True,
            "MCP returned a tool error.")
    response = result.get("structuredContent")
    require(isinstance(response, dict) and response.get("ok") is True
            and response.get("status") == "completed", "MCP tool did not complete.")
    data = response.get("data")
    require(isinstance(data, dict), "MCP tool returned missing or invalid data.")
    return data


def verify_book(row, depth):
    data = completed(row["message"].get("result", {}))
    for side in ("asks", "bids"):
        orders = data.get(side)
        require(isinstance(orders, list) and 0 < len(orders) <= depth,
                f"Expected between 1 and {depth} {side}.")
        for order in orders:
            require(isinstance(order, dict), f"Invalid order in {side}.")
            positive(order.get("price"), "order price")
            positive(order.get("remaining_base_amount"), "remaining order size")


def child_environment(directory):
    env = {**os.environ, "LIGHTER_MCP_DATA_DIR": str(directory)}
    if getattr(sys, "frozen", False):
        # Use each packaged binary's own runtime when spawning it from the checker.
        env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.kernel32.SetDllDirectoryW(None)
        elif sys.platform.startswith("linux"):
            original = env.get("LD_LIBRARY_PATH_ORIG")
            if original is None:
                env.pop("LD_LIBRARY_PATH", None)
            else:
                env["LD_LIBRARY_PATH"] = original
    return env


async def run_checks(args, directory, report):
    env = child_environment(directory)

    async def launch(*arguments, **options):
        return await asyncio.create_subprocess_exec(
            str(args.server), *arguments, env=env, **options
        )

    async def command(*arguments):
        process = await launch(*arguments, stdout=asyncio.subprocess.PIPE,
                               stderr=asyncio.subprocess.DEVNULL)
        try:
            output, _ = await asyncio.wait_for(process.communicate(), timeout=TIMEOUT)
        except TimeoutError:
            process.kill()
            await process.communicate()
            raise
        require(process.returncode == 0, f"CPU Link {' '.join(arguments)} failed.")
        return json.loads(output)

    def passed(name, **details):
        report["checks"].append({"check": name, "status": "pass", **details})
        print(f"PASS  {name}", flush=True)

    version = await command("version")
    require(version.get("product") == "CPU Link" and isinstance(version.get("version"), str),
            "Executable did not identify itself as CPU Link.")
    if args.expect_version:
        require(version["version"] == args.expect_version, "CPU Link version did not match.")
    report["server_version"] = version["version"]
    passed("Server version", version=version["version"])

    process = await launch("serve", stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                           stderr=asyncio.subprocess.DEVNULL, limit=FRAME_LIMIT)
    client = StdioClient(process)
    try:
        initialized = await client.result("initialize", {
            "protocolVersion": PROTOCOL, "capabilities": {},
            "clientInfo": {"name": "CPU Link Checker", "version": "1"},
        }, timeout=60)
        require(initialized.get("protocolVersion") == PROTOCOL
                and "tools" in initialized.get("capabilities", {}),
                "Server did not negotiate the expected MCP protocol and tools capability.")
        client.send({"method": "notifications/initialized"})
        listing = await client.result("tools/list", {})
        names = {entry.get("name") for entry in listing.get("tools", [])}
        require({BOOK, REQUIREMENTS} <= names, "Expected read-only tools are missing.")
        passed("MCP handshake and tool discovery", tools=len(names))

        invalid, = await client.batch("tools/call", [
            tool(BOOK, symbol="BTC", limit=251, deployment=args.deployment),
        ])
        frame = invalid["message"]
        result = frame.get("result", {})
        error_text = json.dumps(frame.get("error") or result.get("content") or "")
        require((frame.get("error") is not None or result.get("isError") is True)
                and "limit must be between 1 and 250" in error_text,
                "Order book depth 251 was not rejected with the expected validation error.")
        passed("Depth limit rejects 251", elapsed_ms=invalid["elapsed_ms"])

        if args.offline:
            report["checks"].append({"check": "Live public market data", "status": "skipped"})
            print("SKIP  Live public market data (--offline)", flush=True)
            return

        result = await client.result("tools/call", tool(
            REQUIREMENTS, symbol="BTC", leverage=20, deployment=args.deployment,
        ))
        data = completed(result)
        require(data.get("symbol") == "BTC" and data.get("leverage") == 20
                and data.get("collateral_symbol") == COLLATERAL[args.deployment],
                "Order requirements did not match BTC, leverage or deployment collateral.")
        minimum = positive(data.get("exact_minimum_margin"), "minimum margin")
        suggested = positive(data.get("recommended_minimum_margin"), "recommended margin")
        require(minimum <= suggested, "Recommended margin was below the exact minimum.")
        passed("Public BTC market requirements", collateral=data["collateral_symbol"])

        for depth in (50, 250):
            rows = await client.batch("tools/call", [
                tool(BOOK, symbol="BTC", limit=depth, deployment=args.deployment) for _ in range(8)
            ])
            for row in rows:
                verify_book(row, depth)
            passed(f"Eight concurrent snapshots at depth {depth}", replies=len(rows),
                   elapsed_ms=max(row["elapsed_ms"] for row in rows),
                   largest_response_bytes=max(row["wire_bytes"] for row in rows))
    finally:
        check_failed = sys.exc_info()[0] is not None
        process.stdin.close()
        try:
            await asyncio.wait_for(process.communicate(), timeout=5)
        except TimeoutError:
            process.kill()
            await process.communicate()
        try:
            stopped = await command("service", "stop")
            require(stopped.get("stopped") is True, "The isolated worker did not confirm shutdown.")
        except (CheckError, OSError, ValueError, TimeoutError):
            if not check_failed:
                raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    package = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
    filename = "cpu-lighter-mcp.exe" if os.name == "nt" else "cpu-lighter-mcp"
    parser.add_argument("--server", type=Path, default=package / "cpu-lighter-mcp" / filename,
                        help="Path to the CPU Link executable (defaults to the adjacent package).")
    parser.add_argument("--expect-version", help="Fail if the server reports a different version.")
    parser.add_argument("--deployment", choices=tuple(COLLATERAL), default="mainnet",
                        help="Deployment for public reads (default: mainnet).")
    parser.add_argument("--offline", action="store_true", help="Run only local protocol checks.")
    parser.add_argument("--report", type=Path, help="Write a JSON report to this local path.")
    args = parser.parse_args()
    args.server = args.server.resolve()
    report = {"schema": 1, "platform": platform.system(), "architecture": platform.machine(),
              "deployment": args.deployment, "mode": "offline" if args.offline else "public",
              "checks": [], "status": "fail"}

    try:
        require(args.server.is_file(),
                "CPU Link executable not found. Pass its path with --server.")
        with TemporaryDirectory(prefix="cpu-link-check-", ignore_cleanup_errors=True) as directory:
            asyncio.run(run_checks(args, Path(directory), report))
        report["status"] = "pass"
    except (CheckError, OSError, ValueError, TimeoutError) as exc:
        message = (str(exc) if isinstance(exc, CheckError) else
                   "CPU Link did not reply within the time limit." if isinstance(exc, TimeoutError)
                   else f"Unable to complete local checks ({type(exc).__name__}).")
        report["error"] = message
        print(f"FAIL  {message}", file=sys.stderr)
    if args.report:
        try:
            with args.report.open("x", encoding="utf-8") as file:
                json.dump(report, file, indent=2)
                file.write("\n")
        except OSError:
            print("FAIL  Could not create report file. Use a new, writable path.", file=sys.stderr)
            return 1
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
