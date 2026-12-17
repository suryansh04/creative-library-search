# Build plan

Design: `docs/design.md`. Each step ends with a check. We do not start the next step until the check passes.

| Step | What we build | Check | Needs from Suryansh |
| --- | --- | --- | --- |
| 1 | Project setup: Python packages, settings file, database | The tests run. The app names a missing key. | Nothing |
| 2 | Code with no AI: image shape, date rules, matching and sorting | Code tests pass, with typed-in correct tags for the 11 images | Nothing |
| 3 | Drive: list and download the images | The app lists all 11 images | Google key, folder shared |
| 4 | Tagging: Claude reads each image | Tags compared with the correct tags. Real cost measured. | Claude API credit |
| 5 | Search: Claude reads the sentence, code finds the images | The 13 searches run. First result saved. | Nothing |
| 6 | Timer: check the folder every 30 seconds | A new image is ready to search in 60 seconds or less | Add one image to Drive |
| 7 | Web page: React, TSX, Watermelon UI | Search works in the browser. A new image appears with no refresh. | Visual style |
| 8 | Submission: README, research note, short note, GitHub, video | A fresh copy runs from the README. No keys in GitHub. | Record the video, send the email |

## If time is short

Keep steps 1 to 6 and step 8. Make the web page simple. Do not skip the 13 searches or the cost check, because the brief asks for them.
