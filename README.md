# ZBT DYNASTY Y3 RECAP: website

The league's weekly recap as a real website on its own domain. It's the same page as the Claude artifact, with three upgrades that only work on a regular website: live scores straight from Sleeper, real team avatars, and a link preview image in iMessage.

## What's in here

| File | What it does |
| --- | --- |
| `index.html` | The website. Built from `page.html` by `wrap.py`. Don't edit it by hand. |
| `page.html` | The page design (same file the Claude artifact uses). |
| `issues/week-N.json` | One written issue per week (format in `ISSUE_FORMAT.md`). |
| `data/` | League data from the public Sleeper API, refreshed every hour. |
| `refresh_data.py` | Pulls the data. |
| `logo.svg`, `og-image.png` | Logo/favicon and the iMessage link preview image. |
| `.github/workflows/refresh.yml` | Hourly job that refreshes data and rebuilds the site. |
| `SITE_URL` | Create this with your address (e.g. `https://zbtdynasty.com`) to turn on the link preview image. |

## Setup (about 20 minutes, around $10 a year)

Recommended host: Cloudflare. It sells domains at cost and hosts the site for free, so you only need one account.

1. **Buy the domain.** Create a free account at dash.cloudflare.com. Go to Domain Registration → Register Domains, search for your name, and buy it (about $10–11 a year for a .com).
2. **Get the code into GitHub.** Done: this private repo holds the site.
3. **Connect hosting.** In Cloudflare go to Workers & Pages → Create → Pages → Connect to Git. Authorize GitHub, pick `zbt-dynasty-recap`, set the framework preset to None, leave the build command empty and set the output directory to `/`. Save and deploy. You get a `*.pages.dev` address within a minute.
4. **Attach the domain.** In the Pages project open Custom domains → Set up a custom domain, then enter your domain. Because the domain is already in Cloudflare, it connects by itself in a few minutes.
5. **Tell Claude the address.** Claude adds it to `SITE_URL`, turns on the preview image, and points the Tuesday recap at the repo.

After that it runs by itself: data refreshes hourly, and each Tuesday's issue goes live when you approve it.

## Weekly flow

Tuesday 7 AM ET, Claude writes `issues/week-N.json` plus the group-text version and sends you the draft. When you approve, it pushes the issue to the repo. The GitHub Action rebuilds and Cloudflare redeploys in about a minute.
