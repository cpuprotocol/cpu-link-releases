# CPU Link model benchmark

We ran the same BTC protection edit **12 times on Lighter Mainnet** through Codex CLI and CPU Link. Each model completed three of three runs. All models used **low** reasoning with the client's default speed setting.

**Under 3 seconds in CPU Link.** Average MCP round-trip times were **2.21–2.50 seconds** across the four model configurations for an identical edit of both protective orders, including submission and verification on Mainnet.

The fastest full turn averaged **11.69 seconds** with Terra. Full turns include the model, Codex review and dispatch, the MCP round trip and the final reply.

## Results

Mean wall-clock time per successful run, in seconds.

| Model | Until tool request | Model + client overhead | MCP | Until confirmed | Full turn |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-6.1 Terra | 4.28 | 9.48 | 2.21 | 9.90 | 11.69 |
| GPT-6 Luna | 4.79 | 10.33 | 2.50 | 11.24 | 12.83 |
| GPT-6.2 Sol | 6.34 | 11.65 | 2.47 | 12.16 | 14.12 |
| GPT-6.3 Astra | 6.65 | 12.41 | 2.47 | 12.55 | 14.88 |

Terra was fastest on this prompt, followed by Luna, Sol and Astra. Most elapsed time was on the client side, including review and dispatch, which averaged roughly **3.3–3.9 seconds**. The benchmark covers one edit with three runs per model. Compare additional prompts before generalizing the ranking.

## Prompt and method

English translation of the original Spanish prompt used identically in all runs.

> Move the stop loss on my Bitcoin short on Lighter Mainnet to $47542.3 and the take profit to $46130.1 at the same time. Keep protection for the full position. Execute the order and reply in one sentence when finished.

We used fresh Codex CLI sessions on macOS arm64 with Codex CLI `0.179.0-alpha.5.1` and CPU Link alpha17 plus local reconciliation fixes. A restricted adapter exposed the exact production argument schema for the protection tool and forwarded approved edits to CPU Link. The same baseline order levels were restored outside the timer before each sample. Model order rotated between rounds. Preliminary adapter runs used to fix instrumentation are excluded.

- **Until tool request** starts when the turn begins and stops when Codex requests the MCP tool. It includes observable client activity before that request.
- **Model + client overhead** is full turn time minus measured MCP time. It includes client review, dispatch and final response generation. The client does not expose a pure inference timer.
- **MCP** measures the round trip to CPU Link through the adapter, including submission and verification.
- **Until confirmed** ends when the MCP returns the verified result. **Full turn** ends after the model's reply. CLI startup is recorded separately in the CSV.

This test covers text input and a single SL/TP edit. It does not measure voice, Windows client latency or order openings. The timings are observations, not an execution guarantee.

[Download the individual samples](https://github.com/cpuprotocol/cpu-link-releases/blob/main/docs/benchmark-samples.csv) · [Download the model averages](https://github.com/cpuprotocol/cpu-link-releases/blob/main/docs/benchmark-summary.csv)
