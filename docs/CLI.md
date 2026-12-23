# CPU Link CLI

CPU Link runs a local MCP server from CPU Protocol. It lets a compatible AI client read your Lighter account and submit instructions such as opening or closing positions and managing stop-loss and take-profit orders. The first public edition is **CLI-only**. The launch targets **Windows x64, macOS Apple Silicon and Intel, and Linux x64 and ARM64**. CPU Link supports Lighter Mainnet, Testnet, and live trading on Lighter's Robinhood Chain deployment. CPU Link desktop packages for Windows, macOS and Linux are planned for a later build.

## Choose your package

Use the CLI-only asset from the version named in the launch announcement. Each package includes Python and the application dependencies.

| Platform | Package |
| --- | --- |
| Windows x64 | `cpu-lighter-mcp-cli-windows-amd64.zip` |
| macOS Apple Silicon | `cpu-lighter-mcp-cli-darwin-arm64.zip` |
| macOS Intel | `cpu-lighter-mcp-cli-darwin-x86_64.zip` |
| Linux x64 | `cpu-lighter-mcp-cli-linux-x86_64.zip` |
| Linux ARM64 | `cpu-lighter-mcp-cli-linux-aarch64.zip` |

On macOS or Linux, run `uname -m` to check your architecture. Linux packages are built against Ubuntu 22.04 and require compatible glibc and a running, unlocked Secret Service keyring, such as GNOME Keyring. macOS stores the API key in Keychain.

## Install on Windows x64

1. Open [CPU Link CLI alpha21](https://github.com/cpuprotocol/cpu-link-releases/releases/tag/v0.2.0-alpha.21) and download the Windows x64 **CLI-only** ZIP. The ZIP includes Python and the application dependencies.
2. Use Windows PowerShell to check the ZIP against the release's SHA-256 value. Replace the example filename with the downloaded ZIP's full path.

```powershell
Get-FileHash -Algorithm SHA256 "C:\path\to\CPU-Link-Windows-x64-CLI-only.zip"
```

3. Extract the entire ZIP into a folder you can keep, such as `C:\Tools\CPU-Link`. Keep the executable and its bundled dependencies together. Set the path below to match your installation.

```powershell
$cpuLink = 'C:\Tools\CPU-Link\cpu-lighter-mcp\cpu-lighter-mcp.exe'
& $cpuLink version
```

Use the same PowerShell session for the commands below. Install and sign in to your preferred AI client separately.

## Install on macOS or Linux

Download the matching ZIP from [CPU Link CLI alpha21](https://github.com/cpuprotocol/cpu-link-releases/releases/tag/v0.2.0-alpha.21). Replace the example filename below and compare the SHA-256 value to the checksum file attached to the release.

```bash
archive="$HOME/Downloads/cpu-lighter-mcp-cli-darwin-arm64.zip"
shasum -a 256 "$archive"  # macOS; use sha256sum "$archive" on Linux
mkdir -p "$HOME/Applications/CPU-Link"
unzip "$archive" -d "$HOME/Applications/CPU-Link"
cpuLink="$HOME/Applications/CPU-Link/cpu-lighter-mcp/cpu-lighter-mcp"
"$cpuLink" version
```

Keep the entire extracted directory. The macOS preview ZIPs are not notarized. Verify the published checksum and use macOS’s first-run approval if prompted. On Linux, if your extractor drops executable permissions, run `chmod +x "$cpuLink"`.

## Verify the release with CPU Link Checker

Starting with alpha21, each CLI ZIP includes a standalone checker and its Python source.
It starts an isolated CPU Link process, negotiates MCP over stdio, checks tool discovery and
order book depth validation, then verifies public BTC market data with concurrent requests.
You can run it before connecting an AI client or configuring a Lighter account.

From the extracted ZIP directory, run one of the following commands.

```powershell
.\cpu-link-check.exe --report cpu-link-check.json
```

```bash
./cpu-link-check --report cpu-link-check.json
```

Add `--offline` to skip live market checks, or `--deployment robinhood` to read Robinhood Chain.
The checker never sends orders. Reports stay local. A passing run exits with code 0, and
a failed check exits with code 1. [Full instructions and test scope](https://github.com/cpuprotocol/cpu-link-releases/blob/main/docs/CHECKER.md) · [Standalone source](https://github.com/cpuprotocol/cpu-link-releases/blob/main/cpu_link_check.py)

## Create and store a Lighter API key

Start in the [Lighter Testnet app](https://testnet.app.lighter.xyz/). Connect your wallet, create a Testnet account if needed, and use the app's API Keys screen to create a dedicated key. Keep the **Account Index**, **API Key Index**, and **API Private Key** from the same account or subaccount on the same network. Testnet and [Mainnet](https://app.lighter.xyz/) each require their own credentials. See the [official Lighter SDK setup example](https://github.com/elliottech/lighter-python/blob/main/examples/system_setup.py).

Run this block with your two numeric indexes. The API private key goes only into the hidden `credentials set` prompt. Keep it out of chats, command arguments, client configuration, and support reports. CPU Link uses the Lighter API private key, never your wallet private key or recovery phrase.

```powershell
$accountIndex = [int](Read-Host 'Lighter Testnet Account Index')
$apiKeyIndex = [int](Read-Host 'Lighter Testnet API Key Index')
& $cpuLink configure --deployment testnet --default-deployment testnet --account-index $accountIndex --api-key-index $apiKeyIndex --default-margin-mode isolated --profile standard --confirm-orders --no-live-trading
& $cpuLink credentials set --deployment testnet
& $cpuLink doctor --deployment testnet
```

On macOS or Linux, use Terminal and the path variable defined above.

```bash
printf 'Lighter Testnet Account Index: '; read -r account_index
printf 'Lighter Testnet API Key Index: '; read -r api_key_index
"$cpuLink" configure --deployment testnet --default-deployment testnet --account-index "$account_index" --api-key-index "$api_key_index" --default-margin-mode isolated --profile standard --confirm-orders --no-live-trading
"$cpuLink" credentials set --deployment testnet
"$cpuLink" doctor --deployment testnet
```

For the remaining CPU Link commands, use `& $cpuLink` in PowerShell and `"$cpuLink"` in macOS or Linux Terminal. Client registration commands are identical once the path variable is set. For Claude Desktop on macOS use the absolute path printed by `printf '%s\n' "$cpuLink"` in the JSON.

Wait for diagnostics to pass before enabling writes. To set up Mainnet later, repeat the configuration, credential and diagnostic commands with `mainnet` and the matching Mainnet indexes and key. Keep Testnet as the default by omitting `--default-deployment` from the Mainnet configuration command. Mainnet orders use real funds.

## Robinhood Chain live trading

CPU Link supports live trading on Lighter's Robinhood Chain deployment (`robinhood`). It uses real USDG and a dedicated API key from the [Lighter Robinhood Chain app](https://robinhoodchain.lighter.xyz/). A live BTC acceptance run verified placing, modifying and canceling a post-only limit order, opening a position, creating reduce-only OCO protection, moving both triggers together, and closing with no open orders.

Run the following with a build that lists `robinhood` in `configure --help`.

```powershell
$accountIndex = [int](Read-Host 'Robinhood Chain Account Index')
$apiKeyIndex = [int](Read-Host 'Robinhood Chain API Key Index')
& $cpuLink configure --deployment robinhood --account-index $accountIndex --api-key-index $apiKeyIndex --confirm-orders --no-live-trading
& $cpuLink credentials set --deployment robinhood
& $cpuLink service restart
& $cpuLink doctor --deployment robinhood
```

Use the Robinhood API private key in the local hidden prompt. If Testnet and Robinhood have identical account and API key indexes, register a key with a different index on one of those networks. Then explicitly name Robinhood Chain in your prompts to select that deployment.

After diagnostics pass, enable live trading with order confirmations still required. The first command uses PowerShell. Use the second command in macOS or Linux Terminal.

```powershell
& $cpuLink configure --deployment robinhood --confirm-orders --live-trading
```

```bash
"$cpuLink" configure --deployment robinhood --confirm-orders --live-trading
```

To disable writes, run the same command with `--no-live-trading` in place of `--live-trading`. Close positions and cancel orders first if you intend to leave the account flat.

### Live BTC acceptance timings

| Verified action | MCP time |
| --- | ---: |
| Place post-only limit order | 0.79 s |
| Modify limit order | 0.76 s |
| Cancel limit order | 0.70 s |
| Open BTC long at 20× isolated | 2.69 s |
| Place full-position reduce-only SL/TP as OCO | 1.27 s |
| Move both SL/TP triggers together | 1.61 s |
| Close the position and clear pending orders | 3.51 s |

These are single-run wall-clock times for the MCP tool request and confirmation calls. Model processing, human review time and independent exchange cross-checks are outside the measurement. The position used less than 1 USDG of allocated margin. The final exchange check showed zero open positions and zero open orders, and live trading was disabled after the run.

## Stdio stress test

Alpha20 queues simultaneous tool calls per client before opening local connections to the shared worker. The public order book is fetched on demand for one market per call. Depth defaults to 50 levels per side and is capped at 250.

We tested the patched alpha20 source through the normal `serve` entry point on macOS Apple Silicon, using live BTC snapshots from Lighter on Robinhood Chain. Each combination ran in three batches after warm-up. Round-trip medians include the upstream market read and local queuing, and exclude model time.

| Simultaneous calls | 50 levels per side | 250 levels per side |
| --- | ---: | ---: |
| 1 | 3/3 completed · 288 ms | 3/3 completed · 300 ms |
| 4 | 12/12 completed · 152 ms | 12/12 completed · 420 ms |
| 8 | 24/24 completed · 464 ms | 24/24 completed · 599 ms |

All **78/78** calls completed with the fix. On the same test, the published alpha19 bridge completed **49/78** and returned `Connection refused` on the remaining calls. A 250-level snapshot was about **291 KB** on the wire. The slowest eight-call batch at that depth completed in **0.92 s**. Both eight-call batches with a deliberate two-second stdout read pause completed (**16/16**). A repeat using the packaged Apple Silicon executable also completed **78/78** standard calls and **16/16** paused-reader calls. The slowest eight-call batch at 250 levels in that repeat took **0.64 s**. Both runs used one macOS test environment. [Download the individual samples](https://github.com/cpuprotocol/cpu-link-releases/blob/main/docs/stdio-stress-alpha20.json).

### Cross-platform validation

The published alpha20 CLI passed **78/78 standard requests** and **16/16 requests with a two-second stdout read pause** on each tested platform. Each run used the normal `serve` entry point and the live BTC order book on Lighter's Robinhood Chain deployment, with three batches per depth and concurrency setting.

The first six rows are median round-trip times per request. The final row is the slowest complete eight-request batch at the maximum depth.

| Levels per side | Concurrent requests | macOS Apple Silicon | Windows x64 | Linux x64 | Linux ARM64 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 1 | 287 ms | 172 ms | 161 ms | 191 ms |
| 50 | 4 | 141 ms | 86 ms | 92 ms | 57 ms |
| 50 | 8 | 352 ms | 242 ms | 284 ms | 257 ms |
| 250 | 1 | 331 ms | 204 ms | 156 ms | 193 ms |
| 250 | 4 | 179 ms | 266 ms | 254 ms | 132 ms |
| 250 | 8 | 476 ms | 328 ms | 238 ms | 233 ms |
| 250 | 8 · slowest batch | 0.64 s | 0.59 s | 0.45 s | 0.43 s |

Windows and Linux ran on GitHub-hosted runners. macOS ran locally on Apple Silicon. The timings include local queuing and the live exchange request, so hardware and network conditions can affect the comparison. [Download the individual samples](https://github.com/cpuprotocol/cpu-link-releases/blob/main/docs/stdio-stress-cross-platform-alpha20.json).

## Connect your AI client

Choose one client below. Register the absolute executable path with the argument `serve`. The AI client starts a local MCP connection when it needs one.

### Codex

```powershell
codex mcp add cpu-lighter -- "$cpuLink" serve
codex mcp list
```

Reopen Codex or start a fresh session. See [Codex MCP setup](https://developers.openai.com/codex/mcp).

### Claude Code

```powershell
claude mcp add --scope user --transport stdio cpu-lighter -- "$cpuLink" serve
claude mcp list
```

Open a fresh Claude Code session and check `/mcp`. See [Claude Code MCP setup](https://code.claude.com/docs/en/mcp).

### Claude Desktop

Open **Settings → Developer → Edit Config**, where local developer configuration is available. Merge this entry into the existing `mcpServers` object, then fully quit and reopen Claude Desktop. Keep the double backslashes in the JSON path.

```json
{
  "mcpServers": {
    "cpu-lighter": {
      "command": "C:\\Tools\\CPU-Link\\cpu-lighter-mcp\\cpu-lighter-mcp.exe",
      "args": ["serve"]
    }
  }
}
```

This same entry works for clients that accept this local `stdio` configuration format. For workspace restrictions and platform setup, see [Claude Desktop local MCP](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop).

### Gemini CLI

```powershell
gemini mcp add --transport stdio --scope user cpu-lighter "$cpuLink" serve
gemini mcp list
```

Open Gemini CLI and check `/mcp`. See [Gemini CLI MCP setup](https://google-gemini.github.io/gemini-cli/docs/tools/mcp-server).

For OpenAI, this guide uses Codex's local `stdio` setup. CPU Link ships as a local process without a hosted MCP endpoint for ChatGPT web.

## Run your first Testnet check

Send this read-only prompt to your client.

> Use CPU Link on Lighter Testnet. Show my trading defaults, positions and open orders. Keep this read-only.

Once the client shows the expected network and account, you can enable Testnet writes. Keep order confirmation enabled for your first session. Client-side tool approval and CPU Link order confirmation are separate.

```powershell
& $cpuLink configure --deployment testnet --confirm-orders --live-trading
```

Try these prompts in sequence on a dedicated test account with test collateral. Check the market minimum first, and replace bracketed values before sending.

1. Show the recommended minimum BTC margin at 20x on Lighter Testnet.
2. On Lighter Testnet, open a BTC long at 20x with isolated margin using [test margin in USDC]. Ask me to confirm.
3. On Lighter Testnet, set my BTC stop loss at 10% loss on margin and take profit at 30% gain on margin.
4. On Lighter Testnet, close my BTC position and cancel pending BTC orders. Verify both are clear.

For exact prices, state both levels explicitly. For percentages, specify whether you mean distance from entry or ROI on margin. A stop intended to lock in a gain can be placed once the market permits that trigger.

```powershell
& $cpuLink configure --deployment testnet --no-live-trading
```

Disabling writes is a permission change. Close positions and cancel orders first if that is your intended outcome.

## Defaults, service and updates

```powershell
& $cpuLink configure --deployment testnet --default-margin-mode isolated
& $cpuLink configure --deployment testnet --market BTC --default-leverage 20 --market-margin-mode isolated
& $cpuLink service status
& $cpuLink service restart
& $cpuLink updates check
```

The per-market configuration applies when your prompt omits those fields. Explicit prompt values override defaults. Use `service restart` when the worker is idle, then reconnect your client if needed. Windows CLI users on alpha19 or later can check the CPU Protocol update feed. If you are still using alpha18 or earlier, install the current ZIP manually once to move to that feed. Use the matching release ZIP for macOS or Linux.

## Troubleshooting and support

- If the client cannot find the server, check the absolute executable path, the `serve` argument and client permissions, then reopen the client.
- If credentials fail, check that the network, two indexes and Lighter API private key all refer to the same account. Rerun `credentials set` locally and then `doctor`.
- If a write is denied, check the network, live trading, confirmation settings and any client-side approval. If it is pending or uncertain, inspect the exchange before sending another instruction. A retry with a new key can represent a new order.

```powershell
& $cpuLink operations --deployment testnet
& $cpuLink operations --deployment testnet --operation-id YOUR_OPERATION_ID --reconcile
& $cpuLink benchmark --help
```

API keys live in Windows Credential Manager, macOS Keychain or the Linux Secret Service keyring. Settings are encrypted locally. CPU Link keeps benchmark reports on your device for manual sharing. Your AI client can receive account and order data returned by tools and process it according to its own privacy settings.

When reporting a problem, share your CPU Link version, AI client, network, prompt and redacted status. Send suspected security issues privately. [CPU Protocol on X](https://x.com/cpuprotocol) carries release and support announcements.

To uninstall, remove the server entry from your AI client and stop the service. If you also want to remove the saved credential, delete it for each configured network before deleting the extracted folder.

```powershell
& $cpuLink service stop
& $cpuLink credentials delete --deployment testnet
```
