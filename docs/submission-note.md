# Submission note

## 1. AI tools

| Tool | Use |
| --- | --- |
| Claude chat | Research and planning |
| Claude Code | Wrote most of the code from my plan, and tested it |
| ChatGPT | Made 3 test images and 1 upload image |
| Claude Haiku 5.5 | Works inside the app: reads images and searches |

I made the decisions and checked the work at each milestone.

### Where AI helped

- **Tags:** 99 of 99 checked tags were correct.
- **Normal searches:** 10 of 10 worked, also with a spelling error such as "saurab kango".
- **Speed:** I built and tested the app in the 2 days of the task.

### Where AI failed

- **Dates:** AI read "class on 2 april" as April 2027. The class was in 2026. Now code controls the year.
- **Loose searches:** "For people who are scared of coding" does not always work. AI gives different related words each time. In my runs, 1 to 3 of 3 such searches passed.
- **Planning:** AI started to write code before the plan was ready. Its first test searches were also too easy.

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
