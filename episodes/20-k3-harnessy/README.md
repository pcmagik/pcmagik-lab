# Best harness for a local LLM? Qwen3.8 27B: Pi 28–29 of 29, nanocoder 24–26

Same prompt (Pixel_Art_Editor, 29 checks), same rig, four coding harnesses: Pi 0.85.1, OpenCode 1.18.31, oh-my-pi 18.2.6, nanocoder 1.30.0, 3 runs each, model reloaded before every run. On Qwen3.8 27B Pi scored 28–29 of 29 and nanocoder 24–26: Pi higher in every run. On Muse Glimmer the ranges overlap for every pair; 3 of 12 editors could not draw on click. oh-my-pi on Qwen3.8 27B ended every run with a harness error. Score = grader 5.1. Harness versions are the ones pinned in September 2026; newer versions may behave differently.

[Watch on YouTube](https://www.youtube.com/shorts/_L9I6fHUsSo)

Prompt: [prompt.txt](prompt.txt)

## Runs

| Run | Model | Variant | Harness | Time | Output tokens | Thinking | tok/s | Lines | Page | Screenshot |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen-pi_r1 | qwen/qwen3.8-27b | bare | pi | 36 min 41 s | 68,277 | 67.64% | 31.02 | 809 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-pi_r1/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-pi_r1/screenshot-1920.png) |
| qwen-pi_r2 | qwen/qwen3.8-27b | bare | pi | 26 min 26 s | 59,689 | 70.8% | 37.63 | 812 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-pi_r2/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-pi_r2/screenshot-1920.png) |
| qwen-pi_r3 | qwen/qwen3.8-27b | bare | pi | 32 min 37 s | 70,451 | 61.83% | 35.99 | 953 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-pi_r3/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-pi_r3/screenshot-1920.png) |
| qwen-opencode_r1 | qwen/qwen3.8-27b | bare | opencode | 36 min 49 s | 74,361 | 68.8% | 33.67 | 876 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-opencode_r1/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-opencode_r1/screenshot-1920.png) |
| qwen-opencode_r2 | qwen/qwen3.8-27b | bare | opencode | 22 min 11 s | 50,517 | 71.84% | 37.94 | 761 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-opencode_r2/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-opencode_r2/screenshot-1920.png) |
| qwen-opencode_r3 | qwen/qwen3.8-27b | bare | opencode | 12 min 23 s | 31,968 | 61.72% | 43.04 | 744 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-opencode_r3/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-opencode_r3/screenshot-1920.png) |
| qwen-omp_r1 | qwen/qwen3.8-27b | bare | omp | 27 min 43 s | 55,433 | 61.14% | 33.33 | 827 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-omp_r1/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-omp_r1/screenshot-1920.png) |
| qwen-omp_r2 | qwen/qwen3.8-27b | bare | omp | 18 min 51 s | 41,598 | 78.6% | 36.77 | 910 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-omp_r2/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-omp_r2/screenshot-1920.png) |
| qwen-omp_r3 | qwen/qwen3.8-27b | bare | omp | 16 min 24 s | 36,885 | 71.94% | 37.47 | 761 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-omp_r3/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-omp_r3/screenshot-1920.png) |
| qwen-nanocoder_r1 | qwen/qwen3.8-27b | bare | nanocoder | 28 min 52 s | 61,722 | 59.87% | 37.0 | 934 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-nanocoder_r1/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-nanocoder_r1/screenshot-1920.png) |
| qwen-nanocoder_r2 | qwen/qwen3.8-27b | bare | nanocoder | 32 min 47 s | 69,953 | 67.44% | 40.0 | 939 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-nanocoder_r2/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-nanocoder_r2/screenshot-1920.png) |
| qwen-nanocoder_r3 | qwen/qwen3.8-27b | bare | nanocoder | 52 min 32 s | 92,378 | 72.86% | 33.0 | 879 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-nanocoder_r3/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/qwen-nanocoder_r3/screenshot-1920.png) |
| muse-pi_r1 | meta/muse-glimmer | bare | pi | 3 min 45 s | 9,071 | 53.54% | 40.36 | 511 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-pi_r1/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-pi_r1/screenshot-1920.png) |
| muse-pi_r2 | meta/muse-glimmer | bare | pi | 2 min 56 s | 7,115 | 34.52% | 40.38 | 500 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-pi_r2/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-pi_r2/screenshot-1920.png) |
| muse-pi_r3 | meta/muse-glimmer | bare | pi | 4 min 17 s | 10,513 | 62.54% | 40.96 | 425 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-pi_r3/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-pi_r3/screenshot-1920.png) |
| muse-opencode_r1 | meta/muse-glimmer | bare | opencode | 5 min 18 s | 12,420 | 52.83% | 39.03 | 569 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-opencode_r1/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-opencode_r1/screenshot-1920.png) |
| muse-opencode_r2 | meta/muse-glimmer | bare | opencode | 5 min 10 s | 11,775 | 32.95% | 37.94 | 685 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-opencode_r2/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-opencode_r2/screenshot-1920.png) |
| muse-opencode_r3 | meta/muse-glimmer | bare | opencode | 4 min 40 s | 10,691 | 26.64% | 38.25 | 775 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-opencode_r3/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-opencode_r3/screenshot-1920.png) |
| muse-omp_r1 | meta/muse-glimmer | bare | omp | 3 min 10 s | 6,704 | 18.23% | 35.32 | 490 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-omp_r1/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-omp_r1/screenshot-1920.png) |
| muse-omp_r2 | meta/muse-glimmer | bare | omp | 3 min 52 s | 8,373 | 21.95% | 36.07 | 548 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-omp_r2/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-omp_r2/screenshot-1920.png) |
| muse-omp_r3 | meta/muse-glimmer | bare | omp | 3 min 12 s | 6,643 | 7.12% | 34.52 | 568 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-omp_r3/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-omp_r3/screenshot-1920.png) |
| muse-nanocoder_r1 | meta/muse-glimmer | bare | nanocoder | 3 min 06 s | 7,179 | 8.52% | 42.1 | 599 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-nanocoder_r1/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-nanocoder_r1/screenshot-1920.png) |
| muse-nanocoder_r2 | meta/muse-glimmer | bare | nanocoder | 4 min 01 s | 9,449 | 29.21% | 42.5 | 498 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-nanocoder_r2/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-nanocoder_r2/screenshot-1920.png) |
| muse-nanocoder_r3 | meta/muse-glimmer | bare | nanocoder | 3 min 06 s | 7,219 | 39.84% | 41.7 | 452 | [open](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-nanocoder_r3/index.html) | [png](https://lab.pcmagik.pl/episodes/20-k3-harnessy/muse-nanocoder_r3/screenshot-1920.png) |

## How to reproduce

Each run below lists what it ran with. A value no run file proves is shown as "not recorded".

| Run | Model | Quantization | Context | K/V cache | max_tokens (largest request) | Engine | Harness | Effort | Rules |
|---|---|---|---|---|---|---|---|---|---|
| qwen-pi_r1 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | 131072 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | pi 0.85.1 | harness default | none (bare) |
| qwen-pi_r2 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | 131072 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | pi 0.85.1 | harness default | none (bare) |
| qwen-pi_r3 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | 131072 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | pi 0.85.1 | harness default | none (bare) |
| qwen-opencode_r1 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | 131072 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | opencode 1.18.31 | harness default | none (bare) |
| qwen-opencode_r2 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | 131072 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | opencode 1.18.31 | harness default | none (bare) |
| qwen-opencode_r3 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | 131072 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | opencode 1.18.31 | harness default | none (bare) |
| qwen-omp_r1 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | 64000 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | omp 18.2.6 | harness default | none (bare) |
| qwen-omp_r2 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | 64000 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | omp 18.2.6 | harness default | none (bare) |
| qwen-omp_r3 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | 64000 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | omp 18.2.6 | harness default | none (bare) |
| qwen-nanocoder_r1 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | not recorded | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | nanocoder 1.30.0 | harness default | none (bare) |
| qwen-nanocoder_r2 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | not recorded | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | nanocoder 1.30.0 | harness default | none (bare) |
| qwen-nanocoder_r3 | qwen/qwen3.8-27b | Q4_K_M | 262144 | K q4_0 / V q4_0 | not recorded | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | nanocoder 1.30.0 | harness default | none (bare) |
| muse-pi_r1 | meta/muse-glimmer | Q4_K_M | 131072 | K f16 / V f16 (LM Studio default) | 65536 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | pi 0.85.1 | harness default | none (bare) |
| muse-pi_r2 | meta/muse-glimmer | Q4_K_M | 131072 | K f16 / V f16 (LM Studio default) | 65536 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | pi 0.85.1 | harness default | none (bare) |
| muse-pi_r3 | meta/muse-glimmer | Q4_K_M | 131072 | K f16 / V f16 (LM Studio default) | 65536 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | pi 0.85.1 | harness default | none (bare) |
| muse-opencode_r1 | meta/muse-glimmer | Q4_K_M | 131072 | K f16 / V f16 (LM Studio default) | 65536 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | opencode 1.18.31 | harness default | none (bare) |
| muse-opencode_r2 | meta/muse-glimmer | Q4_K_M | 131072 | K f16 / V f16 (LM Studio default) | 65536 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | opencode 1.18.31 | harness default | none (bare) |
| muse-opencode_r3 | meta/muse-glimmer | Q4_K_M | 131072 | K f16 / V f16 (LM Studio default) | 65536 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | opencode 1.18.31 | harness default | none (bare) |
| muse-omp_r1 | meta/muse-glimmer | Q4_K_M | 131072 | K f16 / V f16 (LM Studio default) | 64000 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | omp 18.2.6 | harness default | none (bare) |
| muse-omp_r2 | meta/muse-glimmer | Q4_K_M | 131072 | K f16 / V f16 (LM Studio default) | 64000 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | omp 18.2.6 | harness default | none (bare) |
| muse-omp_r3 | meta/muse-glimmer | Q4_K_M | 131072 | K f16 / V f16 (LM Studio default) | 64000 | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | omp 18.2.6 | harness default | none (bare) |
| muse-nanocoder_r1 | meta/muse-glimmer | Q4_K_M | 131072 | K f16 / V f16 (LM Studio default) | not recorded | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | nanocoder 1.30.0 | harness default | none (bare) |
| muse-nanocoder_r2 | meta/muse-glimmer | Q4_K_M | 131072 | K f16 / V f16 (LM Studio default) | not recorded | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | nanocoder 1.30.0 | harness default | none (bare) |
| muse-nanocoder_r3 | meta/muse-glimmer | Q4_K_M | 131072 | K f16 / V f16 (LM Studio default) | not recorded | llama.cpp-win-x86_64-nvidia-cuda12-avx2@2.41.0 | nanocoder 1.30.0 | harness default | none (bare) |

Sources: engine: metrics.json; kv_cache: metrics.json; kv_cache: rig model settings read 2026-09-21 18:20 (seria/pomiary/ustawienia-modeli-2026-09-21.json); K/V unchanged on the rig until 2026-09-26; not logged by this run; quantization: metrics.json

Rig: Ryzen 5 PRO 3600 · 32 GB DDR4 ECC · RTX 3090 24 GB · LM Studio. One variable changed per test. Numbers come straight from the run's metrics.json.
