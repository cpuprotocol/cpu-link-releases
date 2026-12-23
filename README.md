# CPU Link

CPU Link is CPU Protocol's local MCP server for Lighter. Connect a compatible AI client to read account state and manage orders, positions and protection on Lighter Mainnet, Testnet, or Robinhood Chain.

Alpha19 passed live trading acceptance on Robinhood Chain. The joint stop-loss and take-profit edit took **1.61 seconds** in the MCP server during that run. See the [Robinhood Chain setup and full timings](docs/CLI.md#robinhood-chain-live-trading).

The first public edition is **CLI-only**, with launch packages for **Windows x64, macOS Apple Silicon and Intel, and Linux x64 and ARM64**. Desktop packages for Windows, macOS and Linux are planned for a later build. This public repository hosts release packages and user documentation. The development repository currently remains private.

**Under 3 seconds in CPU Link for the benchmarked SL/TP edit.** Across 12 verified Mainnet edits, average MCP round trips ranged from **2.21 to 2.50 seconds** by model configuration. The fastest full Codex turn averaged **11.69 seconds**, including model processing, client review and dispatch, the MCP call and the final reply. See the [benchmark methodology and data](docs/BENCHMARK.md).

- [Download CPU Link CLI alpha21](https://github.com/cpuprotocol/cpu-link-releases/releases/tag/v0.2.0-alpha.21) for Windows x64, macOS Apple Silicon or Intel, and Linux x64 or ARM64.
- [Install and configure from scratch](docs/CLI.md) covers the Windows, macOS and Linux packages, Lighter credentials, Codex, Claude Code, Claude Desktop and Gemini CLI.
- [Stdio stress test](docs/CLI.md#stdio-stress-test) reports 78/78 successful public book calls with the alpha20 bridge fix, including batches of eight simultaneous requests.
- [Verify the release](docs/CHECKER.md) with the bundled standalone checker. It needs no API key or AI client.
- [Ecosystem benchmark](docs/ECOSYSTEM-BENCHMARK.md) compares CPU Link, Lighter Agent Kit and chat without tools using Sol and Terra.
- [Model benchmark](docs/BENCHMARK.md) compares Sol, Luna, Terra and Astra on identical Mainnet edits. The sample CSVs are in the same folder.
- [CPU Protocol documentation](https://www.cpu.capital/docs/index.html#cpu-link) is the product's public guide.

Start with Testnet, keep confirmations enabled and complete read-only diagnostics before enabling writes. CPU Link keeps credentials in the operating system's credential store. Logs and benchmark reports are shared manually.

Existing testers can refer to the [tester channel and updater notes](docs/TESTER-CHANNEL.md).
