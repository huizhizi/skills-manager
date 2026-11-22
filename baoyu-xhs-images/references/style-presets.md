---
AIGC:
    ContentProducer: Minimax Agent AI
    ContentPropagator: Minimax Agent AI
    Label: AIGC
    ProduceID: daa6ef8900a868432d519385804b3f95
    PropagateID: daa6ef8900a868432d519385804b3f95
    ReservedCode1: 304402204e6c44a1f498a474cd85bc2bc134ad41e307da228539db1e05c82ff9b77c4ea80220789eb9b0b7430ebc1f76d06376a9938fd6f00440125bee97f845c0726e873c8b
    ReservedCode2: 30440220588ee137778d781f4175d8ad73f82123083d335a17f95835fd17f268d7ce40f702207d683d5d908a7ee9da116bc023954f92a3ce2507a9a150425a219fced46bd0cd
---

# Style Presets

`--preset X` expands to a style + layout combination. Users can override either dimension.

| --preset | Style | Layout |
|----------|-------|--------|
| `knowledge-card` | `notion` | `dense` |
| `checklist` | `notion` | `list` |
| `concept-map` | `notion` | `mindmap` |
| `swot` | `notion` | `quadrant` |
| `tutorial` | `chalkboard` | `flow` |
| `classroom` | `chalkboard` | `balanced` |
| `study-guide` | `study-notes` | `dense` |
| `cute-share` | `cute` | `balanced` |
| `girly` | `cute` | `sparse` |
| `cozy-story` | `warm` | `balanced` |
| `product-review` | `fresh` | `comparison` |
| `nature-flow` | `fresh` | `flow` |
| `warning` | `bold` | `list` |
| `versus` | `bold` | `comparison` |
| `clean-quote` | `minimal` | `sparse` |
| `pro-summary` | `minimal` | `balanced` |
| `retro-ranking` | `retro` | `list` |
| `throwback` | `retro` | `balanced` |
| `pop-facts` | `pop` | `list` |
| `hype` | `pop` | `sparse` |
| `poster` | `screen-print` | `sparse` |
| `editorial` | `screen-print` | `balanced` |
| `cinematic` | `screen-print` | `comparison` |

## Override Examples

- `--preset knowledge-card --style chalkboard` = chalkboard style with dense layout
- `--preset poster --layout quadrant` = screen-print style with quadrant layout

Explicit `--style`/`--layout` flags always override preset values.
