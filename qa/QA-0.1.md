# QA 0.1, 2026-12-31

Tested on Windows 11 in Chrome (Playwright), local server.

- `qa/check.js`: 30 of 30 passed. Film order, scrolling back, menu, sample pictures, email link and copy button, text fit at 9 sizes (360 to 1920 wide, square windows, a phone on its side), phone pictures on phones, calm mode, no page errors.
- Scrolling: 60 pictures a second on this computer (GTX 1050 Ti), none skipped.
- Face pictures: about 6.2 MB on desktop, 2.2 MB on phones.
- Accessibility scan (axe) at 1440 and 390 wide: two contrast warnings on the night text. Checked by eye: false alarm, the scanner cannot see the dark picture behind the text.
- Looked at by eye: 390x844, 768x1024, 789x889, 1000x980, 1024x768, 1440x810, 1440x900.

After removing the watch sample (0.2): `qa/check.js` 30 of 30 again; work section looked at in 1440x810 and 390x844.

Bugs found and fixed
- The name was cut off in windows that are not wide.
- The second text appeared on top of the sinking letters.

Known issues
- If the pictures fail to load, the night text is pale on a pale wall and hard to read.
- In almost square windows wider than tall, the text comes close to the ear.

Not tested: Firefox, Safari, real phones, slow connections.
