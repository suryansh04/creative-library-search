# Submission note

## AI tools: where they helped and where they failed

| Tool | What I used it for |
| --- | --- |
| Claude (chat) | Research, comparing methods, planning |
| Claude Code | Writing and testing the code from my plan |
| ChatGPT | Making 3 test images and 1 image for the upload test |
| Claude Haiku 5.5 | Inside the product: it reads the images and the searches |

I made the decisions, and I checked the work at each milestone. Claude Code wrote most of the code.

**Where AI helped**
- It reads creatives very well. All 99 tags that I checked were correct.
- It understands short and misspelled searches, such as "DS creative with a face" and "saurab kango".
- It helped me fix the correct answers before the build, so I could not change them later to get a better score.

**Where AI failed**
- **Dates:** Claude changed "class on 2 april" into April 2027, but the class was in 2026. Now code decides the year, not AI.
- **Loose searches:** for the same sentence, Claude gives different related words each time. So the same search can pass one time and fail the next time.
- **Planning:** Claude started to write code when I wanted to plan first. It also gave me a made-up example about the sample images, because it could not see them. Screenshots fixed that.
- **Test searches:** the first set that it suggested was too easy, so we made harder ones.

## How many searches worked

| Searches | First run | 4 runs of the last version |
| --- | --- | --- |
| 10 normal searches | 10 of 10 | 10 of 10 each time |
| 3 harder searches | 1 of 3 | 2, 1, 2 and 1 of 3 |

After the first run, I also used 12 new searches, so that I did not improve the app only for my own test. They went from 9 of 12 to 11, 11 and 12 of 12 in 3 runs. I used them to find errors, so they are not a fully independent test.

## Running cost

| Item | Cost |
| --- | --- |
| Tag 1,000 creatives | About $0.56, one time |
| 1,000 searches | About $0.32 |
| Google Drive, SQLite, checking the folder | Free |

These numbers come from the real token use of 11 images and 13 searches. The app does not call Claude when nothing is new.

## One thing I chose not to build

**Push alerts from Google Drive.** I planned them first, because they sound faster. But they need a public address and a new alert channel at regular times, and each of these can stop working without a clear sign. A check every 30 seconds is simple, and new images were ready in 14 and 36 seconds. For a library of old creatives, that is fast enough.

## What I would build with one more week

1. **Search by meaning (embeddings)** as a second step, only for loose searches such as "scared of coding". Filters would still decide dates, names and "without".
2. **A test with hundreds of real creatives**, with searches that the team writes, not me.
3. **A button to correct a wrong tag**, so that the team can trust the library.
4. **Hosting with a Scaler sign-in**, so that everyone can use it.
