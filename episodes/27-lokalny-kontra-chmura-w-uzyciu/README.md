# Sonnet 5.5 vs Qwen3.8 27B: Both looked done. Then I clicked.

Local Qwen3.8 27B and cloud Sonnet 5.5 built Windows XP desktops that looked finished at startup. On the same prompt, at least one of 3 runs per model had an interaction defect.

Watch Notepad’s New command leave the note intact on Sonnet, the cut-off File menu on Qwen, and the center of the Minesweeper face fail to reset an active game on another Qwen run. With 3 runs per model, this comparison cannot tell which model has defects less often.

[Watch on YouTube](https://www.youtube.com/shorts/2XCEg4n3wTE)

Prompt: [prompt.txt](prompt.txt)

## Runs

| Run | Model | Variant | Harness | Time | Output tokens | Thinking | tok/s | Lines | Page | Screenshot |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen_r1 | qwen/qwen3.8-27b | bare | pi | 31 min 04 s | 66,595 | 54.55% | 35.72 | 963 | [open](https://lab.pcmagik.pl/episodes/27-lokalny-kontra-chmura-w-uzyciu/qwen_r1/index.html) | [png](https://lab.pcmagik.pl/episodes/27-lokalny-kontra-chmura-w-uzyciu/qwen_r1/screenshot-1920.png) |
| qwen_r2 | qwen/qwen3.8-27b | bare | pi | 87 min 55 s | 124,224 | 61.13% | 23.55 | 1,157 | [open](https://lab.pcmagik.pl/episodes/27-lokalny-kontra-chmura-w-uzyciu/qwen_r2/index.html) | [png](https://lab.pcmagik.pl/episodes/27-lokalny-kontra-chmura-w-uzyciu/qwen_r2/screenshot-1920.png) |
| qwen_r3 | qwen/qwen3.8-27b | bare | pi | 67 min 12 s | 107,128 | 58.52% | 26.57 | 1,076 | [open](https://lab.pcmagik.pl/episodes/27-lokalny-kontra-chmura-w-uzyciu/qwen_r3/index.html) | [png](https://lab.pcmagik.pl/episodes/27-lokalny-kontra-chmura-w-uzyciu/qwen_r3/screenshot-1920.png) |
| sonnet_r1 | claude-sonnet-5-5 | bare | claude | 3 min 10 s | 24,597 | not measured yet | 129.31 | 623 | [open](https://lab.pcmagik.pl/episodes/27-lokalny-kontra-chmura-w-uzyciu/sonnet_r1/index.html) | [png](https://lab.pcmagik.pl/episodes/27-lokalny-kontra-chmura-w-uzyciu/sonnet_r1/screenshot-1920.png) |
| sonnet_r2 | claude-sonnet-5-5 | bare | claude | 2 min 50 s | 24,308 | not measured yet | 142.58 | 612 | [open](https://lab.pcmagik.pl/episodes/27-lokalny-kontra-chmura-w-uzyciu/sonnet_r2/index.html) | [png](https://lab.pcmagik.pl/episodes/27-lokalny-kontra-chmura-w-uzyciu/sonnet_r2/screenshot-1920.png) |
| sonnet_r3 | claude-sonnet-5-5 | bare | claude | 2 min 40 s | 24,816 | not measured yet | 155.22 | 663 | [open](https://lab.pcmagik.pl/episodes/27-lokalny-kontra-chmura-w-uzyciu/sonnet_r3/index.html) | [png](https://lab.pcmagik.pl/episodes/27-lokalny-kontra-chmura-w-uzyciu/sonnet_r3/screenshot-1920.png) |

## How to reproduce

Each run below lists what it ran with. A value no run file proves is shown as "not recorded".

| Run | Model | Quantization | Context | K/V cache | max_tokens (largest request) | Engine | Harness | Effort | Rules |
|---|---|---|---|---|---|---|---|---|---|
| qwen_r1 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | 131072 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | pi 0.85.1 | medium | none (bare) |
| qwen_r2 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | 131072 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | pi 0.85.1 | medium | none (bare) |
| qwen_r3 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | 131072 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | pi 0.85.1 | medium | none (bare) |
| sonnet_r1 | claude-sonnet-5-5 | not recorded | not recorded | not recorded | not recorded | not recorded | claude 2.1.310 (Claude Code) net:slirp4netns | medium | none (bare) |
| sonnet_r2 | claude-sonnet-5-5 | not recorded | not recorded | not recorded | not recorded | not recorded | claude 2.1.310 (Claude Code) net:slirp4netns | medium | none (bare) |
| sonnet_r3 | claude-sonnet-5-5 | not recorded | not recorded | not recorded | not recorded | not recorded | claude 2.1.310 (Claude Code) net:slirp4netns | medium | none (bare) |

Sources: engine: metrics.json; engine: not recorded; kv_cache: metrics.json; kv_cache: not recorded; quantization: metrics.json; quantization: not recorded

Rig: Ryzen 5 PRO 3600 · 32 GB DDR4 ECC · RTX 3090 24 GB · LM Studio. One variable changed per test. Numbers come straight from the run's metrics.json.
