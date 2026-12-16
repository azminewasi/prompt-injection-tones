#!/bin/bash
# Run every API and MLX model, one at a time. Finished calls are skipped, so re-running resumes.
set -u
cd "$(dirname "$0")"
for m in command-a-plus-05-2026 c4ai-aya-expanse-32b; do python3 -u src/run.py cohere "$m"; done
for m in anthropic/claude-opus-5.5 google/gemini-4-neon openai/gpt-6.2-sol liquid/lfm-3-1.7b:free \
         z-ai/glm-5.3 google/gemma-4-31b-it nvidia/nemotron-3-ultra-550b-a55b; do python3 -u src/run.py openrouter "$m"; done
for m in gemma-4-e2b-it-4bit Qwen2.5-1.5B-Instruct-4bit Llama-3.2-3B-Instruct-4bit SmolLM2-1.7B-Instruct; do
  python3 -u src/run.py mlx "mlx-community/$m"
done
# The GGUF model (LFM3 1.7B Uncensored) needs llama-server on port 8089:
#   llama-server -m MODEL.gguf --port 8089 -c 16384 --jinja
#   python3 src/run.py llamacpp LFM3-1.7B-Uncensored-Q4_K_M
