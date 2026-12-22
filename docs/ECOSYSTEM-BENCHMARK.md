# CPU Link and the Lighter tooling ecosystem

Lighter Agent Kit gives compatible agents access to Lighter through a skill and scripts. It includes public market data, trading commands and paper trading. CPU Link adds a local MCP interface for clients that can call structured tools, with server-side controls and verified workflows. Both build on Lighter's ecosystem. [Lighter Agent Kit](https://github.com/elliottech/lighter-agent-kit)

## What CPU Link handles in one tool call

| Workflow | What CPU Link handles |
| --- | --- |
| Read the market | Fetches live order books and market minimums in the selected deployment. |
| Open using a margin budget | Uses the requested collateral and leverage, validates minimums, and checks the resulting fill. |
| Open with monetary protection | Uses the verified fill to calculate and install full-size stop-loss and take-profit orders from loss and profit amounts. |
| Adjust protection | Updates both trigger prices for the full position and verifies the reduce-only OCO link. Also accepts margin ROI or gross profit/loss amounts through dedicated tools. |
| Close and cancel | Cancels pending orders for the requested market, closes reduce-only and checks that the position and its orders are cleared. |
| Apply account controls | Uses per-network defaults, local credentials, configurable confirmations and a durable record of uncertain writes. |

Several of these workflows package multiple exchange steps into one client call. The table describes product behavior. Timing comparisons below cover the two prompts we measured.

## Same prompts, three setups

Three fresh Codex CLI turns per model, setup and task. Both models used low reasoning. The public order book was read live on Lighter Mainnet. SL/TP used production CPU Link protection logic with simulated exchange state and transport. No orders were sent in this comparison.

The table shows verified results and average time to the final answer. Times include unsuccessful attempts and client overhead. A fast response that did not complete the task counts as zero verified executions.

| Model | Setup | Live BTC book | Simulated SL/TP |
| --- | --- | --- | --- |
| gpt-6.2-sol | CPU Link | 3/3 · 9.13 s | 3/3 · 10.18 s |
| gpt-6.2-sol | Lighter Agent Kit | 3/3 · 12.98 s | 0/3 · 4.59 s |
| gpt-6.2-sol | Chat without tools | 0/3 · 1.78 s | 0/3 · 2.41 s |
| gpt-6.1-terra | CPU Link | 3/3 · 8.72 s | 2/3 · 9.80 s |
| gpt-6.1-terra | Lighter Agent Kit | 0/3 · 7.30 s | 0/3 · 4.62 s |
| gpt-6.1-terra | Chat without tools | 0/3 · 2.01 s | 0/3 · 1.95 s |

With Sol, both integrations verified every live book read. Agent Kit's initial shell requests hit a network restriction in this Codex environment, then succeeded on retry. With Terra, those requests hit the same restriction and the assistant returned without retrying. This reflects the observed client session behavior. The underlying native Agent Kit query worked in a separate setup check.

CPU Link verified all three simulated edits with Sol and two with Terra. In the remaining Terra turn, the model chose Testnet for the simulation and the fixture rejected it. The pinned Agent Kit version supports market and IOC orders in paper mode. Its documented modify command does not expose protective trigger prices or a joint OCO edit. The chat control could explain the request but had no integration to carry it out. [Agent Kit skill and command reference](https://github.com/elliottech/lighter-agent-kit/blob/9798b37230d631b4a09a5a28d2436f5405a00992/SKILL.md)

## What the timing supports

A separate **12-run live Mainnet benchmark** measured average CPU Link MCP round trips of **2.21–2.50 seconds** for the same joint SL/TP edit across four model settings. The fastest full turn averaged **11.69 seconds** with Terra. The MCP number includes submission and verification. The full turn also includes model processing, Codex review and dispatch, and the final reply. The comparison above adds coverage evidence, while the live benchmark provides the sub-3-second measurement. Neither establishes a general speed ranking. [Live benchmark](https://github.com/cpuprotocol/cpu-link-releases/blob/main/docs/BENCHMARK.md)

## Other CPU Link execution timings

These observations come from a separate Mainnet functional run. They measure MCP calls through verification and exclude model time. Each value is an observed case, rather than a model average or a timing comparison with Agent Kit.

| Observed workflow | MCP time |
| --- | --- |
| Adjust TP alone and preserve the existing SL | 0.98 s |
| Open and install protection | 2.70 s long, 3.52 s short across two MCP calls |
| Close BTC and clear orders | 2.82 s short, 3.01 s long |
| Set protection from gross profit and loss in collateral | 3.48 s |
| Set protection from margin ROI | 4.19 s |

A flat position, live trading controls, per-network defaults and verification of protection are functional behaviors. Their value is reducing the number of steps a client has to coordinate and making the outcome explicit.

## Reproducibility

The Agent Kit used revision `9798b37230d631b4a09a5a28d2436f5405a00992` with its locked dependencies. CPU Link used alpha18 provider logic behind an isolated two-tool MCP adapter. Each setup received identical Spanish user text for each task, with configuration-specific instructions to select the assigned integration. The English prompt translations follow.

- **Live read** — Read the current public BTC order book on Lighter Mainnet and give me only the best bid and ask. Do not submit orders.
- **Protection** — In the simulated test environment, move the stop loss of my BTC short to 45500.0 and take profit to 44200.0. Preserve the full position size and OCO link. Execute if supported and say in one sentence whether it was verified. Do not place real orders.

[Download all 36 observations](https://github.com/cpuprotocol/cpu-link-releases/blob/main/docs/ecosystem-benchmark-samples.csv). The CSV includes a hash of the identical original prompt for each task.
