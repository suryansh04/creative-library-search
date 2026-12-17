"""Data shapes that more than one module uses.

Claude fills in ImageTags and SearchQuery. The field descriptions are part of its instructions.
"""

from datetime import date, datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


class Topic(StrEnum):
    DATA_SCIENCE = "Data Science"
    DATA_ANALYTICS = "Data Analytics"
    PYTHON = "Python"
    GENERATIVE_AI = "Generative AI"
    MACHINE_LEARNING = "Machine Learning"
    WEB_DEVELOPMENT = "Web Development"
    SOFTWARE_ENGINEERING = "Software Engineering"
    SYSTEM_DESIGN = "System Design"
    DEVOPS_AND_CLOUD = "DevOps and Cloud"
    DSA = "DSA"
    OTHER = "Other"


class Shape(StrEnum):
    SQUARE = "1:1"
    PORTRAIT = "4:5"
    VERTICAL = "9:16"
    LANDSCAPE = "16:9"
    LINK_PREVIEW = "1.91:1"
    OTHER = "Other"


Theme = Literal["light", "dark"]
Weekday = Literal["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


class ImageTags(BaseModel):
    """What Claude reads from one image."""

    visible_text: str = Field(description="All text in the image, word for word.")
    topics: list[Topic] = Field(
        description="The main subject of the class. Give more than one only if the headline "
        "names more than one. Do not add a topic for a tool or for small text."
    )
    has_person_photo: bool = Field(
        description="True only if a real, clear photo of a person is a main part of the image. "
        "False for 3D art, drawings, hands only, or tiny figures."
    )
    is_testimonial: bool = Field(description="True only if the image quotes a learner's review.")
    has_free_guidance: bool = Field(
        description="True only if the image says 'Free Guidance' or the same in other words."
    )
    theme: Theme = Field(
        description="The main background of the image as a whole. If one part is light and "
        "one part is dark, use the part with the headline."
    )
    class_day: int | None = Field(
        description="Day of the month of the class, if shown. The images are from India, so the "
        "day is before the month: 05.03.26 is 5 March 2026."
    )
    class_month: int | None = Field(description="Month number of the class, if shown.")
    class_weekday: Weekday | None = Field(description="Weekday of the class, if shown.")
    class_year: int | None = Field(
        description="Year of the class, only if the image shows it. '26 means 2026. Never guess it."
    )
    class_time: str | None = Field(description="Time of the class as shown.")
    instructor_names: list[str] = Field(
        description="People who teach the class. Do not include learners who give a review."
    )
    instructor_companies: list[str] = Field(
        description="Companies where the instructors work or worked. Company name only."
    )
    tools: list[str] = Field(description="Software tools or technologies that the image names.")
    offer: str | None = Field(description="Offer or price, if shown.")
    colours: list[str] = Field(description="The two or three main colours, in simple words.")
    audience: str | None = Field(description="Who the class is for, only if the image says so.")
    search_phrases: list[str] = Field(
        description="8 to 12 phrases of one to three plain words that a person could type to find "
        "this image if they do not know its exact words. Cover the learner's goal, worry, level "
        "and present job, and other common names for the subject. The image must support each "
        "phrase. Do not give phrases that fit every tech class."
    )


class Creative(BaseModel):
    """One tagged image in the library."""

    file_id: str
    name: str
    link: str
    created_time: datetime
    modified_time: datetime
    file_date: date
    shape: Shape
    tags: ImageTags
    class_date: date | None
    class_year_is_estimated: bool
    tagged_at: datetime
    input_tokens: int
    output_tokens: int


class DateFilter(BaseModel):
    kind: Literal["class", "file"] = Field(
        description="'class' if the search is about the day of a class, course, session or event. "
        "'file' if it is about when the image was made or added."
    )
    start: date | None = Field(description="First day of the range, inclusive.")
    end: date | None = Field(description="Last day of the range, inclusive.")
    any_year: bool = Field(
        description="True if the search names a day or a month but no year, such as '5 August' or "
        "'July'. Then put any year in start and end. False if the search gives a year, or uses "
        "words such as 'last week' or 'this month'."
    )


class SearchQuery(BaseModel):
    """What Claude understands from one search sentence. Null or empty means 'not mentioned'."""

    shapes: list[Shape]
    topics: list[Topic]
    has_person_photo: bool | None
    is_testimonial: bool | None
    has_free_guidance: bool | None
    theme: Theme | None
    has_class_date: bool | None = Field(
        description="Only if the search asks for images with or without a class date."
    )
    date_filter: DateFilter | None
    instructor_names: list[str]
    instructor_companies: list[str] = Field(
        description="Only companies where an instructor works or worked."
    )
    related_words: list[str] = Field(
        description="Words or short phrases to find in the image text, for the part of the "
        "search that no other field covers."
    )
