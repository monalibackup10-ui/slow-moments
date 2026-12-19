# Slow Moments by Sanchi

Travel & lifestyle blog: sunsets, treks, old cities and slow moments.

- `index.html` — the whole site (Home with 3D mood-board hero, Journal, About + timeline, My kit, Work with me)
- `p/` — photos

## To start earning
Edit the `SITE` block at the top of the `<script>` in `index.html`:
- `email` — where brand enquiries go
- `newsletter` — signup link (Substack, Mailchimp…)
- `adsense` — Google AdSense publisher id (`ca-pub-…`)
- `links` — affiliate links by kit id: `shoes`, `jacket`, `power`, `tripod`, `sneakers`, `kurta`

Journal posts are drafts: add your own stories and photos before publishing.
Open `index.html` in a browser to preview; any static host (GitHub Pages, Hostinger, Netlify) can serve it.

## The dot portrait (home hero)
The hero draws a portrait from 66,000 glowing dots with three.js (loaded from jsdelivr).
The dots live in `p/dots.txt` (base64 of a packed binary). To rebuild them from another photo:

```bash
pip install scipy "rembg[cpu]"
python tools/make_mask.py photo.jpg mask.png
python tools/make_dots.py photo.jpg mask.png dots.bin preview.png
python -c "import base64;open('p/dots.txt','w').write(base64.b64encode(open('dots.bin','rb').read()).decode())"
```
`make_dots.py` has the face position and framing (`xf, yf`, `X0, Y0`) set for the current photo; adjust them for a new one.
