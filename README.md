<div align="center">

<img alt="Creative Library Search: find any ad creative with a simple sentence" src=".github/assets/banner.webp" width="100%">

<br>

![React 19](https://img.shields.io/badge/React-19-20232a?style=flat-square&logo=react&logoColor=61dafb)
![Vite](https://img.shields.io/badge/Vite-646cff?style=flat-square&logo=vite&logoColor=white)
![Tailwind CSS 4](https://img.shields.io/badge/Tailwind_CSS-4-0b1120?style=flat-square&logo=tailwindcss&logoColor=38bdf8)
![FastAPI](https://img.shields.io/badge/FastAPI-009485?style=flat-square&logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003b57?style=flat-square&logo=sqlite&logoColor=white)
![Claude](https://img.shields.io/badge/Claude-Haiku_5.5-d97757?style=flat-square)

**[Results](#results)** · **[How it works](#how-it-works)** · **[Run locally](#run-locally)** · **[Limits](#limits)**

</div>

<br>

Put a creative in a Google Drive folder. AI tags it automatically. Then type a simple sentence, such as *"dark creative without free guidance"*, and get the matching images with their Drive links.

<p align="center">
  <img src=".github/assets/hero.webp" alt="A search: the images circle, and then the three matches grow into place" width="100%">
</p>

## Features

<table>
  <tr>
    <td width="50%" valign="top">
      <img src=".github/assets/search.webp" alt="A search with one exact match">
      <h3>Simple sentences</h3>
      Type what you need. The page shows what the app understood.
    </td>
    <td width="50%" valign="top">
      <img src=".github/assets/tags.webp" alt="The tags of one image">
      <h3>Automatic tags</h3>
      Each new image gets its topic, theme, date, instructor and more.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src=".github/assets/spelling.webp" alt="A search with a spelling error">
      <h3>Spelling errors are OK</h3>
      "saurab kango" finds Saurabh Kango.
    </td>
    <td width="50%" valign="top">
      <img src=".github/assets/close-results.webp" alt="Close results with no exact match">
      <h3>Close results</h3>
      If nothing matches, the app says so. It shows close images and what is different.
    </td>
  </tr>
</table>

## Results

Tested with 11 images: 8 Scaler samples and 3 images that I made with ChatGPT.

| Check | Result |
| --- | --- |
| 10 real searches | **10 of 10** worked in every run |
| 3 harder searches, such as "For people who are scared of coding" | **Not reliable:** 1 to 3 of 3 in different runs. 2 of 3 in the last 3 runs |
| Tags | 99 of 99 checked tags were correct |
| Time from upload to "ready to search" | 14 and 36 seconds in two uploads |
| Cost to tag 1,000 creatives | **About $0.60** ($0.55 to $0.61 in my runs) |
| Cost of 1,000 searches | About $0.33 ($0.30 to $0.39 in my runs) |

The searches, the correct answers and the saved outputs are in [`backend/evaluation`](backend/evaluation).

I measured the search cost with 11 images. Each search also sends the list of instructor names to Claude, so a search costs a little more in a bigger library.

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/how-it-works-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/how-it-works-light.webp">
  <img alt="When you add an image, Claude reads it and the tags go into SQLite. When you search, Claude changes your sentence into filters, and code finds the matching images and their Drive links." src=".github/assets/how-it-works-light.webp" width="100%">
</picture>

1. **Find.** The app checks the Drive folder every 30 seconds.
2. **Tag.** Claude reads each new image one time. Code measures the shape.
3. **Understand.** Claude changes your sentence into filters. It does not read the images again.
4. **Match.** Code compares the filters with the tags. So dates, names and "without" stay exact.

## Tech stack

| Layer | Tools |
| --- | --- |
| Frontend | React 19, TypeScript, Vite, Tailwind CSS 4, Watermelon UI |
| Backend | Python 3.12, FastAPI, Pillow |
| AI | Claude Haiku 5.5 |
| Data | Google Drive API (view only), SQLite |

## Run locally

**You need:** Git, Python 3.12, Node.js 20.19+ or 22.12+, a [Claude API key](https://platform.claude.com) and a Google account.

**1. Get the code.**

```bash
git clone https://github.com/suryansh04/creative-library-search
cd creative-library-search
```

**2. Drive access.** In [Google Cloud](https://console.cloud.google.com), turn on the Google Drive API. Make a service account and download its JSON key. Share your Drive folder with the service account email, as Viewer.

**3. Settings.** In the project folder, copy `.env.example` to `.env` and fill in the values.

| Variable | What it is |
| --- | --- |
| `ANTHROPIC_API_KEY` | Your Claude API key |
| `GOOGLE_KEY_FILE` | The full path of the JSON key. Keep the file outside this project. |
| `DRIVE_FOLDER_ID` | The last part of the Drive folder link |

**4. Install.** Stay in the project folder. These commands are for Windows. On Mac or Linux, use `.venv/bin/python`.

```bash
python -m venv .venv
.venv\Scripts\python -m pip install -r backend\requirements.txt
cd frontend
npm ci
npm run build
```

**5. Start.**

```bash
cd ..\backend
..\.venv\Scripts\python -m uvicorn app.main:app
```

Open http://127.0.0.1:8000. The first tags need about one minute.

**6. Check.** Run these in `backend`, in a second terminal, after the images have tags. The last two need my 11 test images.

```bash
..\.venv\Scripts\python -m pytest
..\.venv\Scripts\python -m evaluation.check_tags
..\.venv\Scripts\python -m evaluation.check_searches
```

## Limits

- **Harder searches are not reliable.** Claude gives different related words each time, so the results change.
- **11 images is a small test.** I did not test with hundreds.
- **Some years are estimates.** Most creatives show no year. The app tells you when it estimates.
- **Still images only,** directly in the folder. No videos and no subfolders.
- **One laptop.** There is no sign-in, so do not put it on the internet.

## Project structure

```
backend/
  app/            Drive, tags, search and the web server
  evaluation/     test searches, correct answers and results
  tests/          code tests
frontend/
  src/            search page and animation
docs/             research note, submission note, design
```

Read more: [research note](docs/research-note.md) · [submission note](docs/submission-note.md) · [design](docs/design.md)

## Credits

[Watermelon UI](https://ui.watermelon.sh) (MIT). Nunito and Linden Hill fonts (SIL Open Font License). The design follows [mymind](https://mymind.com) and [Cosmos](https://www.cosmos.so). The creatives in the pictures are Scaler samples and my test images.
