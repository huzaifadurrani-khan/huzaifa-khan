# Huzaifa Khan, intro page

- Run: `npm install`, `npm run dev`, open http://127.0.0.1:9001/. Build: `npm run build` (output in `dist`).
- Test: with the page running, `playwright-cli run-code --filename=qa/check.js`. Results: `qa/QA-0.1.md`.
- How it works: the scroll position picks one of 151 rendered pictures (76 upright ones on phones and in windows that are taller than wide). Each text names its moment with `data-at`.
- Render again: set `INTRO_WORK` to a folder with `models/soulless.glb` and `bl/studio_small_09.hdr` (Poly Haven, CC0), run `blender -b --python render/seq.py -- land hi 0 200 1` and the same with `port`, then `python render/pack.py <iseq folder> public/seq`.
- Live: https://huzaifadurrani-khan.github.io/huzaifa-khan/ (the built `dist` folder, on the `gh-pages` branch). `main` holds the source.
- 3D face: Soulless by Ali Rahimi, CC BY 4.0, credited in the footer. Letters: Hanken Grotesk (SIL Open Font License).
