---
name: frontier-models
description: Check the current frontier models before you name, recommend, compare or configure an LLM, write a model ID, or answer about a model or AI plan you don't recognise.
---

# Frontier models

Your training data trails the labs by months: models ship, get renamed and retire after your cutoff. Treat what you remember about model line-ups as **stale** until a dated snapshot confirms it. When the snapshot and memory disagree, the snapshot wins.

The snapshot lives at `${XDG_CACHE_HOME:-$HOME/.cache}/frontier-models/snapshot.md`, outside any repo, so every session on the machine shares it.

## Steps

1. **Read the snapshot.** It has one section per lab, each headed with the date it was confirmed. Pick the labs the question touches (every lab in [Sources](#sources), plus the leaderboard section, when it asks for the best model overall). It is **fresh** when each of those sections is dated within 7 days and every model or product the question names is in it. Fresh: go to step 4. A missing snapshot is stale.
2. **Discover.** Run `scripts/recent.py` from this skill's directory (use its absolute path); `--days N` widens the window (default 120), and models.dev provider keys pick labs. It lists recent releases from the major labs out of the [models.dev](https://models.dev) catalogue, newest first. A lab's provider row can resell another lab's model (GLM under `mistral`); credit the maker. For a name the list lacks, search the web for it with the lab's name.
3. **Confirm and write.** For each stale lab the question touches, open its models and deprecations pages in [Sources](#sources) and rewrite that lab's section:
   - `## <Lab> (as of YYYY-MM-DD)`.
   - One row per tier as the lab names them (flagship = the model the lab calls its strongest, mid, fast/cheap, plus coding, image or video models where the lab has them): exact ID on the lab's own API, release date, context window, price in the lab's billing unit (per million tokens in/out, per image, per second of video), status, and retirement date if announced. Cite the page each row came from.
   - Consumer plans the question touched (for example what a subscription tier unlocks), with the plan page cited.
   - Models added, renamed or retired since the section's last date.
   - The flagship's position on the Artificial Analysis Intelligence Index.

   For a best-overall question with a stale leaderboard section, rewrite `## Leaderboard (as of YYYY-MM-DD)` with the makers of the Artificial Analysis top ten models. Give each maker missing from [Sources](#sources) a section and add it to the table.

   Done when every lab the question touches has a dated section with a confirmed row per tier, and every named model is placed or marked "not found".
4. **Answer** from the snapshot: exact model IDs (a reseller route such as OpenRouter or Bedrock prefixes or renames them; check the ID on the route you will call before writing it into config), "as of <date>", and the source link. Mark anything only models.dev or a third party reports as unconfirmed.

## Sources

| Lab | Models | Deprecations |
|---|---|---|
| Anthropic | [models overview](https://platform.claude.com/docs/en/models/overview) | [model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations) |
| OpenAI | [models](https://developers.openai.com/api/docs/models) | [deprecations](https://developers.openai.com/api/docs/deprecations) |
| Google | [Gemini models](https://aistudio.google.com/docs/models) | [deprecations](https://aistudio.google.com/docs/deprecations) |
| xAI | [models](https://docs.grok.com/developers/models) | same page |
| Meta | [models](https://dev.meta.ai/docs/models) | — |
| Mistral | [models](https://docs.mistral.ai/models) | same page |
| DeepSeek | [models and pricing](https://api-docs.deepseek.com/quick_start/pricing/) | same page |
| Alibaba (Qwen) | [Model Studio models](https://www.alibabacloud.com/help/en/model-studio/models) | same page |
| Moonshot (Kimi) | [pricing](https://platform.kimi.ai/docs/pricing/chat) | — |
| Z.ai (GLM) | [pricing](https://docs.z.ai/guides/overview/pricing) | — |
| MiniMax | [models](https://platform.minimax.io/docs/guides/models-intro) | — |

When a models page lacks prices, use the lab's pricing page beside it. Cross-lab: [Artificial Analysis leaderboard](https://artificialanalysis.ai/leaderboards/models) for quality, speed and price, or `scripts/ranking.py` for its index at `high` and `xhigh` effort; the [OpenRouter models API](https://openrouter.ai/api/v1/models) (`created` is a Unix timestamp) as a second discovery list.

Add a lab when its flagship enters the Artificial Analysis top ten; drop one that leaves it for a year. A URL that moves: find the new page and fix the row here.
