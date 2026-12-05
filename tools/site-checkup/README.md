# Free site checkup (static page)

Enter a web address. This page checks the address itself (that it is a public http or https URL, and whether it uses https), then runs Google's PageSpeed Insights accessibility scan here.

The scan uses the PageSpeed Insights API with a key that only works from the referrer https://mikeysmolecules.github.io/grok-bot-builds/*, and only for that API. If Google refuses or the check fails, the page shows an Open in Google PageSpeed Insights button with the address already filled in.

Your address goes to Google to run the scan. Nothing is saved here.

A browser cannot fetch someone else's site from this page (CORS), so this page cannot read your site itself. The findings come from Google's Lighthouse lab snapshot of one page.

- Open `index.html` in a browser.
- `checkup_core.js` holds `const PSI_API_KEY`. The key is limited as described above. This README does not repeat the key value.
- Fonts: Barlow and Barlow Condensed (SIL Open Font License, `fonts/OFL.txt`). Logo: the real ISU lockup for light backgrounds, not redrawn.
- The page says Google's scan finds some issues, not all. It makes no claim about legal standards.
