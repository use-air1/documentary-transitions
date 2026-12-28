# Reproducible frame QA
From the extracted package root, install requirements and ensure ffmpeg/ffprobe are available. Run:
1. python qa/make_fixtures.py
2. python qa/rawqa.py
3. python qa/batch.py
4. python qa/encodedqa.py

These produce original aligned 16:9 still fixtures and asymmetric moving portrait video fixtures; source video includes nonmusical synthetic test ambience to exercise audio isolation. Nothing claims historical source identity. The 74 × 2 render/decode sweep can take a few minutes. Results go into output/; no source files modified. 
Raw checks assert exact precompression A/B endpoint pixel equality, RGB dimensions, black-edge threshold except deliberately dark/shutter treatments, adjacent-frame global mean absolute change with a deliberate-cut allowance, and exact duplicate visual sequence checks (direct editorial cuts are deliberately exempt). These measurements are useful regression signals, not substitutes for reviewing actual footage, motion continuity, content alignment, exposure, credits or subjective quality.
