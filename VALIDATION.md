# Documentary Transitions v1.1.0 — validation report

**Result: PASS for the tests below; not a guarantee of suitability for arbitrary media.**

## Scope and measured outcomes

- Prior v1.0.0 archive verified SHA256 194dbece8439884fd89e54d12e8afba7b71a3b93460cdc276a3b719f52ac391b before expansion.
- 74 recipes: 60 separately implemented visual treatments plus 14 intentional editorial direct-cut recipes. The latter require semantic alignment and deliberately reuse a direct-cut mechanic. No claim of 74 independent shaders.
- 148 full 24 fps renders, corresponding to 74 aligned 16:9 original stills and 74 asymmetric moving 9:16 original video fixtures. 6,898 decoded video frames (including holds), 2,162 raw transition frames inspected programmatically.
- Both endpoint frames are exact A/B pixels before encoding. Every transition rendered in RGB and source colors remain untouched before and after transition. All 148 streams decoded with FFmpeg, frame counts, aspect ratios, audio presence and WAV durations verified.
- No exact duplicate raw sequence hashes between the 60 rendered visual treatments on either fixture. Direct-cut editorial recipes are intentionally exempt. No unintended near-black edge failure (>0.1% edge samples below RGB max 0.035), with documented dark-shutter/occlusion treatment exceptions.
- Frame-change regression: global adjacent-frame image mean absolute difference (normalized 0–1) measured. No noncut step exceeded 0.19. Largest 0.16339 for intended film shutter opening/closing; next 0.12669 for intentional physical contact sheet. A narrow midpoint cut window excluded for presets designed to cut. This is a diagnostic threshold, not universal perceptual smoothness certification.
- WAV peaks range -28.938 to -22.003 dBFS. All 148 cues fall within 0.4s of intended transition anchor. AAC onset and tail compared to independent WAV stem: max 7.44ms and 3.82ms respectively at 5% of peak. Source audio not included in default rendered transition.
- Unit invariants cover all 74 effects at multiple progress values, exact endpoints, mute samples zero, gain bounds and sample-accurate +100ms offset. Additional custom A/B portrait two-source mask test at 360×640, -30 dBFS / -.08s cue override decoded successfully. Separate custom mute WAV confirmed exactly zero.
- J-cut, L-cut, and source sound-bridge handle export tested: each independently editable original-source audio WAV exactly 2.0s, active intervals within 0.05s of expected timeline cut/overlap boundaries.
- Visual inspection of all 74 midpoint contact-sheet thumbnails; focal and archival detail gallery anchors then corrected to actual aligned fixture coordinates. This was not real-time human review of every entire clip; all frames underwent automated QA. Audio was measured and decoded; subjective listening is not independently verified.
- Standalone package uses both manifests; isolated Codex and Claude Code 2.1.358 installation and byte identity validated separately (see installation receipt in root handoff). Not verified on actual user Windows GUI, Premiere, Resolve or ChatGPT normal plugin import. No remote GitHub publication by this build.

## Interpret the metric

Max noncut MAE is reported per fixture; a low value does not ensure meaningful match geometry, truthful chronology, correct layer segmentation, or good taste. Source-aware masks are static aligned mattes, not tracked masks. Direct-cut recipes require real footage alignment. Gallery stills are invented graphics, not archival sources. All procedural Foley approximations are original synthesized cues, not actual recorded events. No music. Use silence and source audio when appropriate.

## Per-recipe measurements

| Recipe | Mechanism | Still frames | Portrait frames | Max noncut MAE still / moving | Peak dBFS still / moving |
|---|---|---:|---:|---|---|
| film-shutter | rendered | 42 | 42 | 0.1634 / 0.1615 | -22.00 / -22.00 |
| film-gate | rendered | 46 | 46 | 0.0871 / 0.0875 | -22.00 / -22.00 |
| film-burn | rendered | 48 | 48 | 0.0572 / 0.0565 | -22.00 / -22.00 |
| light-leak | rendered | 51 | 51 | 0.0255 / 0.0263 | -22.00 / -22.00 |
| dark-frame | rendered | 42 | 42 | 0.1110 / 0.1092 | -22.00 / -22.00 |
| exposure-ramp | rendered | 49 | 49 | 0.0610 / 0.0611 | -22.00 / -22.00 |
| rack-focus | rendered | 53 | 53 | 0.0076 / 0.0104 | -22.00 / -22.00 |
| defocus-cut | rendered | 44 | 44 | 0.0091 / 0.0074 | -22.00 / -22.00 |
| whip-pan | rendered | 46 | 46 | 0.0286 / 0.0272 | -22.00 / -22.00 |
| tilt-sweep | rendered | 47 | 47 | 0.0342 / 0.0364 | -22.00 / -22.00 |
| zoom-in-cut | rendered | 47 | 47 | 0.0217 / 0.0215 | -22.00 / -22.00 |
| zoom-out-cut | rendered | 49 | 49 | 0.0233 / 0.0229 | -22.00 / -22.00 |
| push-through | rendered | 50 | 50 | 0.0286 / 0.0300 | -22.00 / -22.00 |
| lateral-occlusion | rendered | 49 | 49 | 0.0574 / 0.0539 | -22.00 / -22.00 |
| motion-smear | rendered | 43 | 43 | 0.0102 / 0.0103 | -22.00 / -22.00 |
| handheld-settle | rendered | 47 | 47 | 0.0186 / 0.0186 | -22.00 / -22.00 |
| exclusion-bridge | rendered | 51 | 51 | 0.0154 / 0.0161 | -22.00 / -22.00 |
| difference-bridge | rendered | 44 | 44 | 0.0726 / 0.0657 | -22.00 / -22.00 |
| luma-shadow | rendered | 52 | 52 | 0.0239 / 0.0254 | -22.00 / -22.00 |
| luma-highlight | rendered | 52 | 52 | 0.0314 / 0.0311 | -22.00 / -22.00 |
| grain-exchange | rendered | 49 | 49 | 0.0194 / 0.0278 | -22.00 / -22.00 |
| haze-bridge | rendered | 54 | 54 | 0.0153 / 0.0165 | -22.00 / -22.00 |
| paper-snap | rendered | 47 | 47 | 0.0808 / 0.0827 | -22.00 / -22.00 |
| page-curl | rendered | 54 | 54 | 0.0629 / 0.0656 | -22.00 / -22.00 |
| document-overlay | rendered | 52 | 52 | 0.0999 / 0.0992 | -22.00 / -22.00 |
| photo-stack | rendered | 51 | 51 | 0.0761 / 0.0942 | -22.00 / -22.00 |
| contact-sheet | rendered | 49 | 49 | 0.1267 / 0.1197 | -22.00 / -22.00 |
| torn-paper | rendered | 51 | 51 | 0.0158 / 0.0211 | -22.00 / -22.00 |
| geometry-match | direct editorial | 36 | 36 | 0.0000 / 0.0000 | -28.94 / -28.94 |
| action-match | direct editorial | 35 | 35 | 0.0000 / 0.0000 | -28.94 / -28.94 |
| color-match | direct editorial | 39 | 39 | 0.0000 / 0.0010 | -28.94 / -28.94 |
| sound-bridge | direct editorial | 35 | 35 | 0.0000 / 0.0000 | -28.94 / -28.94 |
| focus-plane-cut | rendered | 53 | 53 | 0.0022 / 0.0027 | -22.00 / -22.00 |
| aperture-breathe | rendered | 48 | 48 | 0.0110 / 0.0117 | -22.00 / -22.00 |
| soft-exposure-dip | rendered | 47 | 47 | 0.0400 / 0.0401 | -22.00 / -22.00 |
| mono-bridge | rendered | 51 | 51 | 0.0100 / 0.0100 | -22.00 / -22.00 |
| white-balance-bridge | rendered | 50 | 50 | 0.0092 / 0.0102 | -22.00 / -22.00 |
| contrast-settle | rendered | 47 | 47 | 0.0063 / 0.0068 | -22.00 / -22.00 |
| highlight-bloom | rendered | 50 | 50 | 0.0011 / 0.0021 | -22.00 / -22.00 |
| halation-bridge | rendered | 51 | 51 | 0.0003 / 0.0016 | -22.00 / -22.00 |
| chromatic-lens-cut | rendered | 44 | 44 | 0.0016 / 0.0029 | -22.00 / -22.00 |
| film-weave | rendered | 45 | 45 | 0.0104 / 0.0103 | -22.00 / -22.00 |
| snapshot-freeze | rendered | 47 | 47 | 0.0378 / 0.0388 | -22.00 / -22.00 |
| radial-shutter-zoom | rendered | 47 | 47 | 0.0046 / 0.0044 | -22.00 / -22.00 |
| roll-settle | rendered | 48 | 48 | 0.0063 / 0.0063 | -22.00 / -22.00 |
| lateral-glide-cut | rendered | 51 | 51 | 0.0163 / 0.0161 | -22.00 / -22.00 |
| vertical-rise-cut | rendered | 50 | 50 | 0.0122 / 0.0130 | -22.00 / -22.00 |
| parallax-crossover | rendered | 53 | 53 | 0.0086 / 0.0091 | -22.00 / -22.00 |
| focal-anchor-match | rendered | 49 | 49 | 0.0307 / 0.0339 | -22.00 / -22.00 |
| source-occlusion-cut | rendered | 47 | 47 | 0.0097 / 0.0185 | -22.00 / -22.00 |
| reflection-bridge | rendered | 52 | 52 | 0.0030 / 0.0045 | -22.00 / -22.00 |
| shadow-focus-mask | rendered | 49 | 49 | 0.0021 / 0.0023 | -22.00 / -22.00 |
| tone-isolation | rendered | 49 | 49 | 0.0061 / 0.0066 | -22.00 / -22.00 |
| registered-overlay-cut | rendered | 49 | 49 | 0.0090 / 0.0131 | -22.00 / -22.00 |
| split-reference-cut | rendered | 54 | 54 | 0.0734 / 0.0731 | -22.00 / -22.00 |
| edge-light-wrap | rendered | 50 | 50 | 0.0003 / 0.0015 | -22.00 / -22.00 |
| paper-field-cut | rendered | 50 | 50 | 0.0483 / 0.0483 | -22.00 / -22.00 |
| projection-strip | rendered | 52 | 52 | 0.1013 / 0.1199 | -22.00 / -22.00 |
| card-turn | rendered | 53 | 53 | 0.0654 / 0.0682 | -22.00 / -22.00 |
| desk-slide | rendered | 53 | 53 | 0.0836 / 0.0840 | -22.00 / -22.00 |
| archive-detail-bridge | rendered | 52 | 52 | 0.0317 / 0.0342 | -22.00 / -22.00 |
| annotation-closeout | rendered | 50 | 50 | 0.0001 / 0.0014 | -22.00 / -22.00 |
| matte-window-match | rendered | 52 | 52 | 0.0882 / 0.0877 | -22.00 / -22.00 |
| ink-paper-bridge | rendered | 51 | 51 | 0.0108 / 0.0112 | -22.00 / -22.00 |
| eyeline-cut | direct editorial | 35 | 35 | 0.0000 / 0.0000 | -28.94 / -28.94 |
| gesture-cut | direct editorial | 35 | 35 | 0.0000 / 0.0000 | -28.94 / -28.94 |
| screen-direction-cut | direct editorial | 35 | 35 | 0.0000 / 0.0000 | -28.94 / -28.94 |
| scale-match-cut | direct editorial | 35 | 35 | 0.0000 / 0.0000 | -28.94 / -28.94 |
| texture-match-cut | direct editorial | 35 | 35 | 0.0000 / 0.0000 | -28.94 / -28.94 |
| shape-rhyme-cut | direct editorial | 35 | 35 | 0.0000 / 0.0000 | -28.94 / -28.94 |
| motivated-reaction-cut | direct editorial | 35 | 35 | 0.0000 / 0.0000 | -28.94 / -28.94 |
| cutaway-return | direct editorial | 35 | 35 | 0.0000 / 0.0000 | -28.94 / -28.94 |
| location-establish-cut | direct editorial | 35 | 35 | 0.0000 / 0.0000 | -28.94 / -28.94 |
| chapter-punctuation-cut | direct editorial | 36 | 36 | 0.0000 / 0.0000 | -28.94 / -28.94 |
