---
name: frontier-models
description: Check the current frontier models before you name, recommend, compare or configure an LLM, write a model ID, or answer about a model or AI plan you don't recognise.
---

# Frontier models

Your training data trails the labs by months: models ship, get renamed and retire after your cutoff. Treat what you remember about model line-ups as **stale** until a dated snapshot confirms it. When the snapshot and memory disagree, the snapshot wins.

The snapshot lives at `${XDG_CACHE_HOME:-$HOME/.cache}/frontier-models/snapshot.md`, outside any repo, so every session on the machine shares it.

## Steps

1. **Read the snapshot.** It is **fresh** when its date is within 7 days and it covers every model or product the question names. Fresh: go to step 4.
2. **Discover.** Run `scripts/recent.py` (beside this file; `--days N` widens the window, default 120; pass models.dev provider keys to pick labs). It lists recent releases from the major labs out of the [models.dev](https://models.dev) catalogue, newest first. A lab's provider row can resell another lab's model (GLM under `mistral`); credit the maker. For a name the list lacks, search the web for it with the lab's name.
3. **Confirm and write.** For each lab in [Sources](#sources), open its models page and deprecations page, and record its current tiers. Rewrite the snapshot:
   - `As of YYYY-MM-DD` on the first line.
   - Per lab, one row per tier (flagship, mid, fast/cheap, plus coding, image or video models where the lab has them): exact API ID, release date, context window, price per million tokens in/out, status, and retirement date if announced. Cite the page each row came from.
   - Consumer plans the question touched (for example what a subscription tier unlocks), with the plan page cited.
   - `New since last snapshot`: models added, renamed or retired.
   - Quality: each lab's flagship position on the Artificial Analysis Intelligence Index.

   Done when every lab in Sources has a confirmed row per tier and every named model is placed or marked "not found".
4. **Answer** from the snapshot: exact model IDs, "as of <date>", and the source link. Mark anything only models.dev or a third party reports as unconfirmed.

## Sources

| Lab | Models | Deprecations |
|---|---|---|
| Anthropic | [models overview](https://docs.anthropic.com/en/docs/about-claude/models/overview) | [model deprecations](https://docs.anthropic.com/en/docs/about-claude/model-deprecations) |
| OpenAI | [models](https://platform.openai.com/docs/models) | [deprecations](https://platform.openai.com/docs/deprecations) |
| Google | [Gemini API models](https://ai.google.dev/gemini-api/docs/models) | [deprecations](https://ai.google.dev/gemini-api/docs/deprecations) |
| xAI | [models](https://docs.x.ai/docs/models) | same page |
| Meta | [Meta AI](https://ai.meta.com/) | — |
| Mistral | [models](https://docs.mistral.ai/getting-started/models/) | same page |
| DeepSeek | [models and pricing](https://api-docs.deepseek.com/quick_start/pricing) | same page |
| Alibaba (Qwen) | [Model Studio models](https://www.alibabacloud.com/help/en/model-studio/models) | same page |
| Moonshot (Kimi) | [pricing](https://platform.moonshot.ai/docs/pricing/chat) | — |
| Z.ai (GLM) | [pricing](https://docs.z.ai/guides/overview/pricing) | — |
| MiniMax | [models](https://platform.minimax.io/docs/guides/models-intro) | — |

Cross-lab: [Artificial Analysis](https://artificialanalysis.ai/) for quality, speed and price; the [OpenRouter models API](https://openrouter.ai/api/v1/models) (`created` is a Unix timestamp) as a second discovery list.

Add a lab when its flagship enters the Artificial Analysis top ten; drop one that leaves it for a year. A URL that moves: find the new page and fix the row here.
