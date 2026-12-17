# Creative Library Search

Put a creative in a Google Drive folder, and it gets tags automatically. Then find it with a simple sentence, such as "9:16 Data Science creative with instructor photo".

## Results

I tested with 11 images: 8 Scaler samples and 3 images that I made with ChatGPT.

| Check | Result |
| --- | --- |
| 10 real searches | 10 of 10 worked, in the first run and in all 4 runs of the last version |
| 3 harder searches, such as "For people who are scared of coding" | 1 of 3 in the first run. 2, 1, 2 and 1 of 3 in 4 runs of the last version |
| Tags | 99 of 99 checked tags were correct |
| Time from "added to Drive" to "ready to search" | 14 and 36 seconds in two uploads |
| Cost to tag 1,000 creatives | About $0.56, from measured token use |
| Cost of 1,000 searches | About $0.32 |

For searches 1 to 10, a pass means that the app showed all the correct images and no others. For the harder searches, a pass means that a correct image was first. The searches, the correct answers and the outputs are in [backend/evaluation](backend/evaluation). The fourth run was a check of a fresh copy, so its output is not saved there.

## How it works

1. The app checks the Drive folder every 30 seconds.
2. Claude Haiku 5.5 reads each new image one time and writes its tags: topic, theme, class date, instructor, company, text and more. Code measures the shape.
3. The tags go into a SQLite file.
4. When you search, Claude changes your sentence into filters. It does not see the images again.
5. Code matches the filters with the tags. The page shows what the app understood, the matching images and their Drive links.

If nothing matches, the app says so. It then shows close images and what is different about each one.

## How to run it

You need Python 3.12, Node.js 22.12 or newer, a Claude API key and a Google account.

### 1. Get access to the Drive folder

1. Make a project in [Google Cloud](https://console.cloud.google.com) and turn on the Google Drive API.
2. Make a service account in that project and download its JSON key. Keep the key outside this folder.
3. Share your Drive folder with the email of the service account, as Viewer.

### 2. Add your settings

Copy `.env.example` to `.env` and fill in the three values.

### 3. Install

Windows:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r backend\requirements.txt
cd frontend
npm ci
npm run build
```

Mac or Linux: use `.venv/bin/python` in place of `.venv\Scripts\python`, and `/` in paths.

### 4. Start

From the main folder:

```
cd backend
..\.venv\Scripts\python -m uvicorn app.main:app
```

Open http://127.0.0.1:8000. The first check tags all JPG, PNG and WebP images in the folder.

## How to check it

In the `backend` folder, after the images have tags:

```
..\.venv\Scripts\python -m pytest
..\.venv\Scripts\python -m evaluation.check_tags
..\.venv\Scripts\python -m evaluation.check_searches
```

The code tests need no keys. The search check uses Claude and costs less than one cent. The tag and search checks compare with my 11 test images, so they need the same images in your folder.

## Limits

- **Harder searches are not reliable.** Claude adds related words to a loose sentence, and these words change from run to run. The correct image is usually in the results, but it is not always first.
- **11 images is a small test.** It shows that the method works. It does not show how it works with hundreds.
- **Dates can be wrong.** Most creatives show a class day but no year, so the app estimates the year and says so. A Drive date is not always the day someone made the image.
- **Only images directly in the folder.** No videos and no subfolders.
- **It runs on one laptop.** It has no sign-in, so do not put it on the internet as it is.
- You cannot search for clothes, objects or design style, because the app does not save tags for them.

## More

- [Research note](docs/research-note.md)
- [Submission note](docs/submission-note.md): AI tools, cost, what I did not build and what is next
- [Design](docs/design.md)

## Credits

Page parts: [Watermelon UI](https://ui.watermelon.sh) (MIT). Fonts: Nunito and Linden Hill (SIL Open Font License). The look of the page follows [mymind](https://mymind.com), and the search animation follows [Cosmos](https://www.cosmos.so).
