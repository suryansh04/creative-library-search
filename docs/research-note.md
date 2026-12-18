# Research note: Creative Library Search

Creative Library Search lets the Scaler creative team find old creatives in Google Drive with a simple sentence. I wrote this note before the build. I updated the tools part after it, and the last section shows what changed.

## Who it is for

This tool is for the marketing and creative team at Scaler. They have hundreds of old creatives in Google Drive, with names like `image (31).png`. The name tells nothing, so a person must open the files one by one. With this tool, the person types what they need, such as "9:16 Data Science creative with instructor photo", and gets the matching images with their Drive links.

## What is in scope and what is not

I want the first version to be small and useful. When a new image comes into the folder, the tool tags it automatically with its topic, shape, instructor, class date, offer and text. Then the team searches with a simple sentence. I test it with 10 normal searches and 3 harder ones, and I report how many work.

Some things are not in this version. It works only with still images, not videos. You cannot search by design style or by how well an ad performed. I also do not host it for the whole team yet. For the demo, it runs on my laptop.

## Tools and data sources, and why

I looked at ready tools first, like Gemini in Drive and paid asset libraries. But I wanted a small tool that I can test and explain.

- **Google Drive:** the creatives are already there, and standard API use is free. The app has view-only access.
- **A check every 30 seconds:** this finds new files with no public address and no extra service.
- **Claude Haiku 5.5:** it reads each image and writes the tags. It is cheap: about $0.60 for 1,000 images, from measured token use.
- **SQLite:** it keeps the tags in one file, with no server.
- **Search:** AI turns your sentence into filters, and code does the matching. So dates and names stay exact. For a search like "scared of coding", the AI adds words like "zero coding", and code looks for them in the tags and the image text.
- **Typos:** the AI gets the saved names, so "saurab kango" finds Saurabh Kango.
- **No search by meaning (embeddings):** it can treat "with" and "without" as the same. Exact filters passed all 10 normal searches.
- **React and Watermelon UI:** for the search page.

**Data:** the images and their Drive dates. I test with 8 Scaler samples and 3 images that I made with ChatGPT.

**One limit:** a Drive date is not always the day someone made the image. I use the earlier of "Created" and "Modified".

## What changed during the build

- **New files:** I first planned push alerts from Google Drive through a Cloudflare tunnel. They need a public address and a new alert channel at regular times. A check every 30 seconds does the same job with much less to break. In two uploads, a new image was ready to search in 14 and 36 seconds.
- **Search phrases:** after the first test, I added one more tag, which holds short phrases that a person could type, such as "career change". It helps the harder searches, but they are still not reliable.
