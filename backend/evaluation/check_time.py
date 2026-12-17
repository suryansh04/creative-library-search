"""Shows the time from "added to Drive" to "ready to search" for one image.

Add an image to Drive while the app runs. Then, in the backend folder:
python -m evaluation.check_time "image (104).png"
"""

import sys

from app.config import DATABASE_PATH
from app.database import Database

TARGET_SECONDS = 60


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit('Give one file name: python -m evaluation.check_time "image.png"')
    for creative in Database(DATABASE_PATH).list_creatives():
        if creative.name == sys.argv[1]:
            seconds = (creative.tagged_at - creative.created_time).total_seconds()
            result = "PASS" if seconds <= TARGET_SECONDS else "TOO SLOW"
            print(f"{result}: {seconds:.0f} seconds (target: {TARGET_SECONDS})")
            return
    raise SystemExit(f"No tagged image has the name {sys.argv[1]}")


if __name__ == "__main__":
    main()
