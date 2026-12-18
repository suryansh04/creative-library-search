# Submission note: Creative Library Search

Creative Library Search lets the Scaler creative team find old creatives in Google Drive with a simple sentence. This note covers the AI tools that I used, the running cost, one thing that I did not build, and my plan for one more week.

## 1. AI tools

| Tool | Model | Use |
| --- | --- | --- |
| Claude chat | Sonnet 5.5, high effort | Research and planning |
| Claude Code | Opus 5.5, medium effort | Wrote most of the code from my plan, and tested it |
| ChatGPT | GPT Image 2.6 | Made 3 test images and 1 upload image |
| Claude API, inside the app | Haiku 5.5 | Reads each image, and reads each search |

I made the decisions and checked the work at each milestone.

### Where AI helped

- **Tagging (Haiku 5.5):** nobody has to tag images by hand. Claude reads each image and writes its topic, instructor, date, offer and text. I checked 99 tags, and all 99 were correct.
- **Searching (Haiku 5.5):** you type a normal sentence, and Claude changes it into exact filters. It corrects spelling, so "saurab kango" finds Saurabh Kango. All 10 normal searches worked.
- **Building (Opus 5.5):** it wrote most of the code and 96 code tests. It also tested the page in a browser and found 12 bugs, for example a white page after a search in an empty library. So I finished and tested the app in the 2 days of the task.
- **Planning (Sonnet 5.5):** it compared options with me, for example instant Drive alerts and a check every 30 seconds.

### Where AI failed

- **Dates (Haiku 5.5):** I searched "class on 2 april". Claude guessed the year 2027, but the class was in 2026, so the search found nothing. Now Claude gives only the day and the month, and code checks every year.
- **Loose searches (Haiku 5.5):** for "For people who are scared of coding", Claude guesses related words, such as "zero coding". It guesses different words each time, so sometimes it misses the correct image. In my runs, 1 to 3 of 3 such searches worked.
- **Building (Opus 5.5):** it started to write code before I approved the plan. Its first test searches were too easy. Its README had two wrong steps. A test in a new copy of the project found them.

## 2. Running cost

| Item | Cost |
| --- | --- |
| Tag 1,000 creatives | **About $0.60**, one time ($0.55 to $0.61 in my runs) |
| 1,000 searches | About $0.33 ($0.30 to $0.39 in my runs) |
| Google Drive and SQLite | Free |

I calculated these costs from the real token use in my test runs, with 11 images and 25 test searches. Each search also sends the list of instructor names to Claude, so a search costs a little more in a bigger library.

## 3. One thing I did not build

**Instant alerts from Google Drive.**

- **Why not:** they need a public web address and regular renewal. This adds more parts that can fail.
- **What I did:** the app checks the folder every 30 seconds.
- **Result:** new images were ready to search in 14 and 36 seconds. This is fast enough for a creative library.

## 4. With one more week

1. **Search by meaning**, to make loose searches reliable.
2. **Test with hundreds of creatives**, with searches from the Scaler team.
3. **Add a button to correct a wrong tag.**
4. **Host the app with a sign-in**, so that the full team can use it.
