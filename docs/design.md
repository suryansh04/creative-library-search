# Design: Creative Library Search

Date: 17 December 2026. Status: built.

## 1. Goal

A person adds an image to a Google Drive folder. The app tags it with no manual work. The team types a simple sentence and sees the matching images with their Drive links.

We must show three things:
1. New images get tags automatically.
2. How many of 10 real searches work. We also run 3 harder searches.
3. The measured cost to tag 1,000 images.

## 2. How it works

```
Drive folder --(check every 30 s)--> sync --> tagger (Claude) --> SQLite
                                                                    |
Web page --(sentence)--> query reader (Claude) --> matcher (code) --+--> results
```

Claude reads each image one time. A search sends only the sentence and the list of saved names to Claude.

## 3. Tech stack

| Part | Choice |
| --- | --- |
| Backend | Python 3.12, FastAPI |
| Drive access | Service account, view only |
| AI | Claude Haiku 5.5, JSON output, low effort |
| Images | Pillow |
| Storage | SQLite, with small pictures on disk |
| Frontend | React, TSX, Vite, Tailwind 4, Watermelon UI |
| Tests | pytest, and scripts for tags, searches and cost |

FastAPI serves the built web page. One command starts the full app. The app accepts connections from this laptop only.

## 4. Parts

| File in `backend/` | Job |
| --- | --- |
| `app/config.py` | Reads the settings from `.env` |
| `app/models.py` | The shared data shapes: tags and search filters |
| `app/drive.py` | Lists and downloads Drive files |
| `app/images.py` | Measures the shape, makes the small picture, prepares the image for Claude |
| `app/claude.py` | One shared way to ask Claude |
| `app/tagger.py` | Claude reads an image |
| `app/query_reader.py` | Claude reads a search sentence |
| `app/dates.py` | The date rules |
| `app/database.py` | Saves and loads data |
| `app/sync.py` | Compares the folder with the database and tags new images |
| `app/matcher.py` | Matches filters and words, and sorts results. No AI here. |
| `app/search.py` | One full search: `query_reader`, then `matcher` |
| `app/main.py` | Web addresses and the 30-second timer |
| `evaluation/` | Correct tags, 13 searches, and the scripts that check them |

The web page is in `frontend/`.

## 5. Find new images

The app checks the folder at start, and then every 30 seconds. Only one check runs at a time.

| What the check finds | What the app does |
| --- | --- |
| New image | Downloads and tags it |
| Image content changed | Tags it again |
| Only the name changed | Updates the name, with no AI call |
| Image not in the folder now | Hides it from search |
| Not a JPG, PNG or WebP file | Ignores it |

If an image fails, the app tries it again at the next check. It stops after 3 tries and shows the image as "failed". Other images continue. A restart of the app gives failed images 3 new tries.

If Claude or Drive is down, this does not count as a try. The next check tries again.

### When to change to push alerts

We measure the time from "added to Drive" to "ready to search". **Target: 60 seconds or less for one image.** Measured: 14 and 36 seconds in two uploads (`backend/evaluation/results/delay-test.txt`).

If the time is longer, we first find the slow part. Push alerts remove only the wait for the next check, which is 30 seconds at most. They do not make the tagging faster. If the wait is the problem, we add push alerts. They will start the same `sync` function, so the other parts do not change.

## 6. Tags

**Measured by code:** shape. The app picks the nearest of 1:1, 4:5, 9:16, 16:9 and 1.91:1, with a 3% tolerance. If none is near, the shape is "Other".

**Read by Claude:**
- Topic, one or more: Data Science, Data Analytics, Python, Generative AI, Machine Learning, Web Development, Software Engineering, System Design, DevOps and Cloud, DSA, Other. The topic is the main subject only.
- Person's photo, yes or no. Only a real, clear photo counts.
- Testimonial, yes or no.
- Free guidance, yes or no.
- Theme, light or dark. This is the main background of the full image.
- Class day, month and weekday, and the year only if the image shows it.
- Class time, instructor names, instructor companies, tools, offer, colours, audience, and all visible text.
- Search phrases: 8 to 12 short phrases that a person could type to find the image, such as "career change". We added these after the first search test.

## 7. Dates

- **Class date:** read from the image.
- **File date:** the earlier of Drive "Created" and "Modified". We save both.

Code finds the year of a class date in this order:
1. The year on the image.
2. The year in which the day and weekday match, nearest to the file date.
3. The year of the file date. For 29 February, the nearest year that has this day.

The day is before the month, as in India: 05.03.26 is 5 March 2026.

The page shows "estimated" for years from steps 2 and 3.

A search about a class or session uses the class date. Other date searches use the file date. If an image has no class date, the app uses its file date. The page shows which date it used.

## 8. Search

1. Claude changes the sentence into filters and related words. It gets today's date and the saved instructor and company names, so it can correct spelling errors.
2. Code keeps only the images that match **all** filters.
3. If there are related words, an image must also contain at least one of them.
4. Images with more matching words come first. Then newer images come first.

**Rules**
- Yes/no filters can be "yes", "no" or "not mentioned". So "without free guidance" becomes "no".
- If a search gives two topics, an image with one of them matches.
- A part of a name matches, such as "pulkit" for "Pulkit Aneja".
- A day or month with no year, such as "March classes", matches all years. Code does this, because Claude sometimes chose the wrong year.
- Words such as "creative", "image" and "masterclass" are not used as search words.
- If Claude finds no filter and no word, the page asks the user to add detail. It does not show all images.

**Example:** "dark creative without free guidance" becomes: theme = dark, free guidance = no.

**No exact match:** the page says so. It can show up to 6 close results, each with the conditions that did not match. An image must match at least one condition to be a close result.

## 9. Web page

One page with these parts:
- Large search box, and buttons with the most common tags in the library. A button starts a search with its text.
- "Understood as" line with the filters and words.
- Image cards with the small picture, file name, main tags, class date and an "Open in Drive" button.
- The full library, newest first, before a search. New images appear here without a page refresh.
- A status line: the number of tagged images, failures and the last check time.

- A large view of one image with all its tags. It opens when you click an image.
- The search animation: the images shrink and join a turning wheel during a search. Copies of the images fill the wheel. The matches then grow into their places, and the other images fade away. It never delays the search request. It is off if the computer is set to show less motion.

The style follows mymind: light grey page, large italic search text, images in columns. Fonts: Linden Hill (a free font near Louize) and Nunito.

| Address | Result |
| --- | --- |
| `GET /api/search?q=` | Understood filters, exact results, close results |
| `GET /api/creatives` | All tagged images |
| `GET /api/status` | Counts and last check time |
| `GET /thumbnails/{id}.jpg` | Small picture |

## 10. Errors

| Problem | Result |
| --- | --- |
| Drive does not answer | The page shows the error. The app tries again at the next check. |
| Claude fails during tagging | The image gets another try, 3 in total. |
| One file cannot be downloaded | Only this file gets another try, 3 in total. The other images continue. |
| No credit, or Claude does not answer in 60 seconds | This does not count as a try. The next check tries again. |
| Claude fails during a search | The page says that search is not available now. It does not show wrong results. |
| A key is missing | The app does not start, and says which key is missing. |

## 11. Tests

1. **Code tests:** shape, date rules, matching, sorting, and sync with a fake Drive and a fake AI.
2. **Tag check:** compares the tags of the 11 images with the correct tags, field by field.
3. **Search check:** the 13 searches. Pass rule: 8 or more of searches 1 to 10 must give exactly the correct files. 2 or more of searches 11 to 13 must show a correct file first.
4. **Time check:** the time from "added" to "ready to search".
5. **Cost check:** real token use for each image, multiplied to 1,000 images. Search cost is shown separately.

**To keep the test honest:**
- The Claude instructions must not contain the 13 test searches or their answers.
- We do not change a correct answer to get a pass.
- We report the result of the first run and of the last run.

## 12. Secrets

The Claude key is in `.env`. The Google key file is outside the project folder. Git ignores `.env`, key files, the database and the small pictures.

## 13. Not in this version

Videos, search by design style, ad performance, hosting for the team, a screen to correct tags, push alerts, and embeddings. We add embeddings only if the search check fails because of missing meaning, and not because of a wrong tag.

"Without" works only for the yes/no filters. A search such as "not Data Science" is not supported.

## 14. Known risks

- The Tableau image is light at the top and dark at the bottom. Claude can read its theme incorrectly. This affects search 7.
- Loose searches, such as 11 to 13, depend on the related words that Claude gives. These words change from run to run, so the results also change.
- 11 images show that the method works. They do not show that it works for hundreds.
- All test images have the same file date, so we cannot fully test searches by file date.

## 15. Build order

1. Drive, image and tag code. Then tag the 11 images and check the tags and the cost.
2. Search code. Then run the 13 searches.
3. Timer, web addresses and web page. Then measure the time.
4. README, updated research note, short note and video.
