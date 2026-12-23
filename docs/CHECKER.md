# Verify CPU Link with CPU Link Checker

CPU Link Checker runs outside the server and validates its public MCP interface over stdio.
It is distributed as a standalone executable and as the auditable, standard-library-only
source file `cpu_link_check.py`. No AI client, Python installation or API key is required
for the bundled executable.

## Run the checker

Download the ZIP for your operating system and verify it against the release's
`SHA256SUMS.txt`. Extract the entire ZIP. Open a terminal in that directory.

**Windows PowerShell**

```powershell
.\cpu-link-check.exe --report cpu-link-check.json
```

**macOS or Linux**

```bash
./cpu-link-check --report cpu-link-check.json
```

Run without `--report` for console output only. With `--report`, choose a new filename.
The JSON stays on your computer and contains the version, platform, check results and timing
measurements. It contains no credentials, account data or order book payloads.

## What it checks

- Launches the packaged CPU Link server and verifies its reported version.
- Negotiates MCP, discovers the tools, and checks that depth 251 is rejected before a market fetch.
- In online mode, verifies public BTC order requirements and the shape of eight simultaneous
  order book responses at depths 50 and 250 per side.

The checker starts a temporary local service with an isolated data directory. It only uses
public market tools and never submits orders. Network access is required for the live public
market checks. Use `--offline` for the version, MCP handshake, discovery and depth-limit
checks with the public market checks skipped. Use `--deployment robinhood` to test the
Robinhood Chain deployment instead of the default Lighter Mainnet.

A passing run exits with code 0. A failed check or an unwritable report exits with code 1.
An online failure may reflect the exchange or your connection. Run `--offline` to check
local startup separately. The checker verifies the read-only surface covered above.
Authenticated trading behavior requires a separate acceptance test.

## Run the source against a specific installation

Anyone with Python 3.11 or newer can inspect or run the same checker source without
installing any Python packages. Provide the absolute path to the CPU Link executable.

```bash
python3 cpu_link_check.py --server /path/to/cpu-lighter-mcp --expect-version 0.2.0a21
```

```powershell
py -3 cpu_link_check.py --server 'C:\Tools\CPU-Link\cpu-lighter-mcp\cpu-lighter-mcp.exe'
```

The checker is maintained by CPU Protocol and can be run independently against a selected
binary. Its results are reproducible self-checks. The release checksum verifies the ZIP's
bytes, while the checker exercises the extracted program's behavior.
