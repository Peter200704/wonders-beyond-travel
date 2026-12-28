# Wonders Beyond Travel

A lightweight, static travel journal. Articles live in Markdown files in the repository; the build turns each one into a fast, search-friendly page. No database or editor account is required.

The included Kyoto and coast stories are **design demos only**. They are not the author's travel reports; replace or remove them before launch. Your 20 articles were not included because their text was not supplied.

## Write and preview a story

1. Install Python 3.11 or newer.
2. From the repository folder, install the one build dependency and generate the site:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   $env:SITE_URL = "http://localhost:8000"
   $env:SITE_BASE_PATH = "/"
   python build.py
   python -m http.server 8000 --directory dist
   ```

3. Open `http://localhost:8000` to preview. Stop the local server with `Ctrl+C`.
4. Add an article as `content/posts/your-story-slug.md`. Copy the front matter below, replace every value, and write the article in Markdown beneath the second `+++` line:

   ```toml
   +++
   title = "Your story title"
   description = "A clear one- or two-sentence summary for search and sharing."
   date = "2026-12-28"
   category = "City guides"
   read_time = "7 min read"
   cover = "/assets/your-cover.svg"
   cover_alt = "Describe what is actually visible in the image."
   featured = false
   demo = false
   tags = ["Place", "Travel style"]
   +++

   ## Your first section

   Write your article here in Markdown.
   ```

   Dates use `YYYY-MM-DD`. Keep the filename as a lowercase, hyphenated slug. Put the cover image in `assets/` and use its `/assets/...` path. `cover_alt` should describe the real image; don't leave demo image descriptions on a replacement story. Use `featured = true` for the story shown in the homepage hero.

5. Run `python build.py` again to update `dist/`. Commit the Markdown and image source files, not `dist/` (it is generated and ignored). To launch with your 20 existing articles, create one Markdown file per article and remove the two demo files once your own stories are in place.

If you prefer to edit in a browser, create `content/posts/your-story-slug.md` with GitHub's **Add file** button, paste the front matter and article, then commit to `main`. The Pages workflow builds and publishes the change. Upload any cover image into `assets/` first and reference its path in the article.

The generator checks required article fields and creates the homepage, searchable/category-filterable journal, individual article pages, RSS feed, sitemap, robots file, and a 404 page. Edit the introduction and privacy/disclosure copy in the corresponding strings in `build.py` to make them your own.

## Publish with GitHub Pages

The included GitHub Actions workflow builds the site and publishes it whenever changes are pushed to `main`.

1. Push this repository to GitHub.
2. In the repository, open **Settings > Pages** and set **Build and deployment > Source** to **GitHub Actions**.
3. Push your article files to `main`. The **Deploy travel journal** workflow will publish the generated site. The initial address is `https://peter200704.github.io/wonders-beyond-travel/`.
4. For a custom domain, set the workflow's `SITE_URL` to the domain origin and `SITE_BASE_PATH` to `/`, then configure the domain and DNS in GitHub Pages. Hosting and domain registration are external to this repository.

To build on your own host, install `requirements.txt`, run `python build.py`, and publish the contents of `dist/`. Set `SITE_URL` to your public origin (for example `https://example.com`) and `SITE_BASE_PATH` to the path prefix where the site is hosted (for example `/wonders-beyond-travel`). Set the base path to `/` for a root-domain site.

## Advertising and affiliate links

The outlined ad/partner spaces are placeholders; there are no ad scripts, affiliate URLs, tracking IDs, or connected accounts. They do not generate revenue. Before using a network or affiliate program, apply to it yourself, follow its current terms, add only your actual approved links, and clearly disclose commissions, sponsorships, hosted stays, and gifts near the relevant recommendation. Keep `content` honest and verify time-sensitive travel details. The starter disclosure page is publishing guidance, not legal advice; update it to match your actual setup and applicable requirements.

This site has no analytics or ad tracking configured. If you add analytics, ads, or other third-party services, update the privacy page to reflect what they collect and how readers can learn more.
