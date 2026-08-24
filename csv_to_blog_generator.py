import os
import re
import pandas as pd

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH


# ============================================================
# CONFIGURATION
# ============================================================

INPUT_FOLDER = "input"
OUTPUT_FOLDER = "output"

MIN_WORDS_PER_PARAGRAPH = 80

# These are the 7 CSV files you currently have
CSV_FILES = [
    "activities_info.csv",
    "Events_Info.csv",
    "food_info.csv",
    "places_info_clean.csv",
    "reviews_clean.csv",
    "stay_info.csv",
    "travel_route_clean.csv"
]


# ============================================================
# TEXT CLEANING
# ============================================================

def clean_text(value):
    if value is None:
        return ""

    try:
        if pd.isna(value):
            return ""
    except Exception:
        pass

    text = str(value).strip()

    if not text:
        return ""

    text = text.replace("***", "")
    text = text.replace("**", "")
    text = text.replace("__", "")
    text = text.replace("`", "")

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def clean_blog(text):
    if not text:
        return ""

    text = str(text)

    text = text.replace("***", "")
    text = text.replace("**", "")
    text = text.replace("__", "")
    text = text.replace("`", "")

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    text = re.sub(
        r"\n\s*\n\s*\n+",
        "\n\n",
        text
    )

    return text.strip()


def count_words(text):
    if not text:
        return 0

    return len(text.split())


# ============================================================
# CSV READER
# ============================================================

class CSVReader:

    def __init__(self, input_folder):
        self.input_folder = input_folder

    def read_csv(self, filename):

        filepath = os.path.join(
            self.input_folder,
            filename
        )

        if not os.path.exists(filepath):
            print(f"WARNING: File not found: {filename}")
            return None

        encodings = [
            "utf-8-sig",
            "utf-8",
            "cp1252",
            "latin1"
        ]

        for encoding in encodings:

            try:

                df = pd.read_csv(
                    filepath,
                    encoding=encoding,
                    low_memory=False
                )

                # Remove completely empty columns
                df = df.dropna(
                    axis=1,
                    how="all"
                )

                # Remove unnamed columns
                unnamed = [
                    col
                    for col in df.columns
                    if str(col).lower().startswith("unnamed")
                ]

                if unnamed:
                    df = df.drop(
                        columns=unnamed
                    )

                # Clean column names
                df.columns = [
                    str(col).strip()
                    for col in df.columns
                ]

                print()
                print("=" * 70)
                print(f"LOADED: {filename}")
                print(f"Rows: {len(df)}")
                print(f"Columns: {len(df.columns)}")
                print(f"Encoding: {encoding}")
                print("=" * 70)

                return df

            except Exception as e:
                last_error = e

        print(
            f"ERROR: Could not read {filename}"
        )

        print(
            f"Reason: {last_error}"
        )

        return None


# ============================================================
# FIELD SEARCH
# ============================================================

def normalize_field_name(name):

    return re.sub(
        r"[^a-z0-9]",
        "",
        str(name).lower()
    )


def find_field(record, names):

    normalized_record = {}

    for key in record:

        normalized_record[
            normalize_field_name(key)
        ] = key

    for name in names:

        normalized_name = normalize_field_name(
            name
        )

        if normalized_name in normalized_record:

            original_key = normalized_record[
                normalized_name
            ]

            return clean_text(
                record[original_key]
            )

    return ""


# ============================================================
# ENTRY NAME
# ============================================================

def get_entry_name(record, number):

    names = [

        "Name",
        "name",

        "Place Name",
        "place_name",

        "Property Name",
        "property_name",

        "Event Name",
        "event_name",

        "Activity Name",
        "activity_name",

        "Restaurant Name",
        "restaurant_name",

        "Cafe Name",
        "cafe_name",

        "Food Name",
        "food_name",

        "Route Name",
        "route_name",

        "Title",
        "title",

        "Location",
        "location"
    ]

    result = find_field(
        record,
        names
    )

    if result:
        return result

    return f"Entry {number}"


# ============================================================
# COMMON FIELDS
# ============================================================

def get_location(record):

    return find_field(
        record,
        [
            "Location",
            "location",
            "Address",
            "address",
            "Area",
            "area",
            "Village",
            "village",
            "Taluka",
            "taluka",
            "District",
            "district",
            "Venue",
            "venue"
        ]
    )


def get_description(record):

    return find_field(
        record,
        [
            "Description",
            "description",
            "Discription",
            "discription",
            "About",
            "about",
            "Details",
            "details",
            "Overview",
            "overview"
        ]
    )


def get_category(record):

    return find_field(
        record,
        [
            "Category",
            "category",
            "Sub Category",
            "sub_category",
            "Subcategory",
            "subcategory",
            "Type",
            "type"
        ]
    )


def get_price(record):

    return find_field(
        record,
        [
            "Price",
            "price",
            "Price Range",
            "price_range",
            "Price Per Night",
            "price_per_night",
            "Average Cost",
            "average_cost",
            "Ticket Price",
            "ticket_price",
            "Cost",
            "cost"
        ]
    )


def get_rating(record):

    return find_field(
        record,
        [
            "User Rating",
            "user_rating",
            "User rating",
            "Rating",
            "rating",
            "Star Rating",
            "star_rating",
            "Star ratings"
        ]
    )


def get_reviews(record):

    return find_field(
        record,
        [
            "Review Count",
            "review_count",
            "Reviews",
            "reviews",
            "Review",
            "review"
        ]
    )


def get_website(record):

    return find_field(
        record,
        [
            "Website",
            "website",
            "URL",
            "url"
        ]
    )


def get_contact(record):

    return find_field(
        record,
        [
            "Contact Number",
            "contact_number",
            "Phone",
            "phone",
            "Telephone",
            "telephone"
        ]
    )


def get_email(record):

    return find_field(
        record,
        [
            "Email",
            "email"
        ]
    )


def get_amenities(record):

    return find_field(
        record,
        [
            "Amenities",
            "amenities",
            "Facilities",
            "facilities"
        ]
    )


def get_transport(record):

    return find_field(
        record,
        [
            "Transport Availability",
            "transport_availability",
            "Transportation",
            "transportation",
            "Transport",
            "transport"
        ]
    )


def get_parking(record):

    return find_field(
        record,
        [
            "Parking Available",
            "parking_available",
            "Parking Availability",
            "parking_availability",
            "Parking",
            "parking"
        ]
    )


def get_booking(record):

    return find_field(
        record,
        [
            "Booking Required",
            "booking_required",
            "Booking",
            "booking",
            "Where To Book",
            "where_to_book"
        ]
    )


def get_opening_hours(record):

    opening = find_field(
        record,
        [
            "Opening Time",
            "opening_time",
            "Opening",
            "opening"
        ]
    )

    closing = find_field(
        record,
        [
            "Closing Time",
            "closing_time",
            "Closing",
            "closing"
        ]
    )

    if opening and closing:
        return f"{opening} to {closing}"

    if opening:
        return opening

    if closing:
        return closing

    return ""


def get_dates(record):

    start = find_field(
        record,
        [
            "Start Date",
            "start_date",
            "Date",
            "date"
        ]
    )

    end = find_field(
        record,
        [
            "End Date",
            "end_date"
        ]
    )

    if start and end:
        return f"{start} to {end}"

    if start:
        return start

    return ""


def get_time(record):

    start = find_field(
        record,
        [
            "Start Time",
            "start_time"
        ]
    )

    end = find_field(
        record,
        [
            "End Time",
            "end_time"
        ]
    )

    if start and end:
        return f"{start} to {end}"

    if start:
        return start

    return ""


def get_cuisine(record):

    return find_field(
        record,
        [
            "Cuisine",
            "cuisine",
            "Cuisine Types",
            "cuisine_types",
            "Cuisines Types",
            "cuisines_types"
        ]
    )


def get_dishes(record):

    return find_field(
        record,
        [
            "Popular Dishes",
            "popular_dishes",
            "Popular dishes",
            "Dishes",
            "dishes"
        ]
    )


def get_duration(record):

    return find_field(
        record,
        [
            "Duration",
            "duration"
        ]
    )


def get_difficulty(record):

    return find_field(
        record,
        [
            "Difficulty Level",
            "difficulty_level",
            "Difficulty",
            "difficulty"
        ]
    )


def get_suitable_for(record):

    return find_field(
        record,
        [
            "Suitable For",
            "suitable_for",
            "Best For",
            "best_for"
        ]
    )


def get_highlights(record):

    return find_field(
        record,
        [
            "Highlights",
            "highlights"
        ]
    )


def get_nearby(record):

    return find_field(
        record,
        [
            "Nearby Attractions",
            "nearby_attractions",
            "Nearby attractions",
            "Attractions",
            "attractions"
        ]
    )


# ============================================================
# CATEGORY DETECTION
# ============================================================

def detect_category(csv_name, record):

    text = (
        csv_name
        + " "
        + " ".join(record.keys())
    ).lower()

    if (
        "restaurant" in text
        or "food" in text
        or "cafe" in text
        or "cuisine" in text
    ):
        return "food"

    if (
        "hotel" in text
        or "property" in text
        or "stay" in text
        or "accommodation" in text
    ):
        return "stay"

    if (
        "event" in text
        or "festival" in text
    ):
        return "event"

    if (
        "activity" in text
        or "tour" in text
        or "experience" in text
    ):
        return "activity"

    if "review" in text:
        return "review"

    if "route" in text:
        return "route"

    if "place" in text:
        return "place"

    return "tourism"


# ============================================================
# ROW CONVERSION
# ============================================================

def row_to_record(row):

    record = {}

    for column in row.index:

        value = clean_text(
            row[column]
        )

        if value:
            record[str(column)] = value

    return record


# ============================================================
# LOCAL BLOG WRITER
# ============================================================

class BlogWriter:

    def generate(
        self,
        csv_name,
        entry_number,
        total_entries,
        record
    ):

        category = detect_category(
            csv_name,
            record
        )

        name = get_entry_name(
            record,
            entry_number
        )

        location = get_location(record)
        description = get_description(record)
        category_value = get_category(record)
        price = get_price(record)
        rating = get_rating(record)
        reviews = get_reviews(record)
        amenities = get_amenities(record)
        transport = get_transport(record)
        parking = get_parking(record)
        booking = get_booking(record)
        opening_hours = get_opening_hours(record)
        dates = get_dates(record)
        times = get_time(record)
        cuisine = get_cuisine(record)
        dishes = get_dishes(record)
        duration = get_duration(record)
        difficulty = get_difficulty(record)
        suitable_for = get_suitable_for(record)
        highlights = get_highlights(record)
        nearby = get_nearby(record)
        website = get_website(record)
        contact = get_contact(record)
        email = get_email(record)

        # ----------------------------------------------------
        # PARAGRAPH 1
        # ----------------------------------------------------

        p1 = []

        p1.append(
            f"{name} is part of the available tourism information "
            f"for Goa and represents one of the entries recorded "
            f"in the dataset."
        )

        if location:
            p1.append(
                f"The recorded location for this entry is "
                f"{location}."
            )

        if category_value:
            p1.append(
                f"It is classified under {category_value}, "
                f"which provides context about the nature of "
                f"the listing."
            )

        if description:
            p1.append(
                description
            )

        if highlights:
            p1.append(
                f"The listed highlights include {highlights}."
            )

        if not description:

            p1.append(
                f"The available record provides specific details "
                f"about {name}, allowing travellers to understand "
                f"the entry using the information collected in "
                f"the tourism dataset."
            )

        paragraph1 = " ".join(p1)

        # ----------------------------------------------------
        # PARAGRAPH 2
        # ----------------------------------------------------

        p2 = []

        if category == "food":

            p2.append(
                f"For travellers considering {name}, "
                f"the available dining information provides "
                f"useful details about the listing."
            )

            if cuisine:
                p2.append(
                    f"The recorded cuisine information is "
                    f"{cuisine}."
                )

            if dishes:
                p2.append(
                    f"Popular dishes listed in the record include "
                    f"{dishes}."
                )

            if rating:
                rating_text = (
                    f"The available rating is {rating}"
                )

                if reviews:
                    rating_text += (
                        f", with {reviews} reviews recorded"
                    )

                rating_text += "."

                p2.append(
                    rating_text
                )

            if price:
                p2.append(
                    f"The listed price information is {price}."
                )

            if opening_hours:
                p2.append(
                    f"The recorded operating hours are "
                    f"{opening_hours}."
                )

            if amenities:
                p2.append(
                    f"Available amenities or facilities include "
                    f"{amenities}."
                )

        elif category == "stay":

            p2.append(
                f"For travellers considering {name} as a "
                f"place to stay, the recorded property information "
                f"provides practical details about the listing."
            )

            if amenities:
                p2.append(
                    f"The listed amenities include {amenities}."
                )

            if rating:
                p2.append(
                    f"The recorded rating information is "
                    f"{rating}."
                )

            if reviews:
                p2.append(
                    f"The dataset records {reviews} reviews."
                )

            if price:
                p2.append(
                    f"The available price information is "
                    f"{price}."
                )

            if parking:
                p2.append(
                    f"Parking information is recorded as "
                    f"{parking}."
                )

            if booking:
                p2.append(
                    f"Booking information is recorded as "
                    f"{booking}."
                )

        elif category == "event":

            p2.append(
                f"For travellers interested in events, "
                f"the recorded information for {name} provides "
                f"details that can help with basic trip planning."
            )

            if dates:
                p2.append(
                    f"The recorded date information is "
                    f"{dates}."
                )

            if times:
                p2.append(
                    f"The available time information is "
                    f"{times}."
                )

            if location:
                p2.append(
                    f"The recorded venue or location is "
                    f"{location}."
                )

            if booking:
                p2.append(
                    f"Booking information is recorded as "
                    f"{booking}."
                )

            if transport:
                p2.append(
                    f"Transport availability is listed as "
                    f"{transport}."
                )

            if parking:
                p2.append(
                    f"Parking information is listed as "
                    f"{parking}."
                )

        elif category == "activity":

            p2.append(
                f"The activity information gives travellers "
                f"a practical overview of what is recorded for "
                f"{name}."
            )

            if duration:
                p2.append(
                    f"The listed duration is {duration}."
                )

            if difficulty:
                p2.append(
                    f"The recorded difficulty level is "
                    f"{difficulty}."
                )

            if suitable_for:
                p2.append(
                    f"The activity is described as suitable for "
                    f"{suitable_for}."
                )

            if price:
                p2.append(
                    f"The available cost information is {price}."
                )

            if booking:
                p2.append(
                    f"Booking information is recorded as "
                    f"{booking}."
                )

            if transport:
                p2.append(
                    f"Transport availability is listed as "
                    f"{transport}."
                )

        elif category == "route":

            p2.append(
                f"For travellers exploring Goa, the recorded "
                f"route information for {name} can provide "
                f"context for understanding the travel option "
                f"described in the dataset."
            )

            if location:
                p2.append(
                    f"The location information associated with "
                    f"the route is {location}."
                )

            if duration:
                p2.append(
                    f"The recorded duration is {duration}."
                )

            if highlights:
                p2.append(
                    f"The listed highlights are {highlights}."
                )

            if nearby:
                p2.append(
                    f"Nearby attractions recorded in the data "
                    f"include {nearby}."
                )

        else:

            p2.append(
                f"The available information for {name} includes "
                f"several details that can help a visitor "
                f"understand the listing before considering it "
                f"as part of a Goa travel plan."
            )

            if category_value:
                p2.append(
                    f"The recorded category is {category_value}."
                )

            if location:
                p2.append(
                    f"The recorded location is {location}."
                )

            if rating:
                p2.append(
                    f"The available rating information is "
                    f"{rating}."
                )

            if price:
                p2.append(
                    f"The available price information is "
                    f"{price}."
                )

            if highlights:
                p2.append(
                    f"The listed highlights include "
                    f"{highlights}."
                )

        paragraph2 = " ".join(p2)

        # ----------------------------------------------------
        # PARAGRAPH 3
        # ----------------------------------------------------

        p3 = []

        p3.append(
            f"Visitors considering {name} can use the recorded "
            f"information as a reference when planning their "
            f"Goa travel experience."
        )

        if nearby:
            p3.append(
                f"The dataset lists the following nearby "
                f"attractions or related places: {nearby}."
            )

        if transport:
            p3.append(
                f"Transport information is recorded as "
                f"{transport}."
            )

        if parking:
            p3.append(
                f"Parking information is recorded as "
                f"{parking}."
            )

        if booking:
            p3.append(
                f"The recorded booking information is "
                f"{booking}."
            )

        if opening_hours:
            p3.append(
                f"The available timing information is "
                f"{opening_hours}."
            )

        if website:
            p3.append(
                f"The source record also provides a website "
                f"for further reference."
            )

        if contact:
            p3.append(
                f"Contact information is available in the "
                f"source record."
            )

        if email:
            p3.append(
                f"An email contact is also included in the "
                f"available information."
            )

        p3.append(
            f"Overall, the information for {name} should be "
            f"understood according to the details recorded in "
            f"the dataset, including its location, category and "
            f"other available practical information."
        )

        paragraph3 = " ".join(p3)

        # ----------------------------------------------------
        # MAKE SURE PARAGRAPHS ARE LONG ENOUGH
        # ----------------------------------------------------

        fallback_details = []

        for key, value in record.items():

            if not value:
                continue

            if len(fallback_details) >= 6:
                break

            readable_key = str(key).replace(
                "_",
                " "
            )

            fallback_details.append(
                f"{readable_key}: {value}"
            )

        if fallback_details:

            additional = (
                " Additional recorded information includes "
                + "; ".join(fallback_details)
                + "."
            )

        else:

            additional = (
                f" The available dataset contains the recorded "
                f"information associated with {name}."
            )

        paragraphs = [
            paragraph1,
            paragraph2,
            paragraph3
        ]

        for i in range(3):

            paragraphs[i] = clean_blog(
                paragraphs[i]
            )

            while count_words(paragraphs[i]) < MIN_WORDS_PER_PARAGRAPH:

                paragraphs[i] += additional

        return paragraphs


# ============================================================
# DOCX FORMATTER
# ============================================================

class DOCXFormatter:

    def setup_document(self):

        document = Document()

        section = document.sections[0]

        section.top_margin = Inches(0.7)
        section.bottom_margin = Inches(0.7)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)

        normal = document.styles["Normal"]

        normal.font.name = "Calibri"
        normal.font.size = Pt(11)

        return document

    def add_title(
        self,
        document,
        csv_name
    ):

        clean_name = os.path.splitext(
            csv_name
        )[0]

        clean_name = clean_name.replace(
            "_",
            " "
        )

        clean_name = clean_name.replace(
            "-",
            " "
        )

        title = (
            f"{clean_name.title()} - "
            f"Goa Travel Guide"
        )

        title_para = document.add_paragraph()

        title_para.alignment = (
            WD_ALIGN_PARAGRAPH.CENTER
        )

        title_run = title_para.add_run(
            title
        )

        title_run.bold = True
        title_run.font.size = Pt(24)

        subtitle = document.add_paragraph()

        subtitle.alignment = (
            WD_ALIGN_PARAGRAPH.CENTER
        )

        subtitle_run = subtitle.add_run(
            f"Travel Blog Collection — {csv_name}"
        )

        subtitle_run.italic = True
        subtitle_run.font.size = Pt(10)

        document.add_page_break()

    def add_entry(
        self,
        document,
        entry_number,
        entry_name,
        paragraphs
    ):

        # Entry heading
        heading = document.add_heading(
            entry_name,
            level=1
        )

        heading.paragraph_format.space_after = Pt(6)

        # Entry number
        number_para = document.add_paragraph()

        number_run = number_para.add_run(
            f"Entry {entry_number}"
        )

        number_run.bold = True
        number_run.font.size = Pt(9)

        # Add exactly the generated paragraphs
        for text in paragraphs:

            text = clean_blog(text)

            if not text:
                continue

            paragraph = document.add_paragraph()

            paragraph.paragraph_format.space_after = Pt(10)

            paragraph.paragraph_format.line_spacing = 1.15

            paragraph.add_run(
                text
            )

        # Page break between entries
        document.add_page_break()

    def save(
        self,
        document,
        output_path
    ):

        document.save(
            output_path
        )

        print(
            f"SUCCESS: {output_path}"
        )


# ============================================================
# MAIN GENERATOR
# ============================================================

class TravelBlogGenerator:

    def __init__(self):

        self.reader = CSVReader(
            INPUT_FOLDER
        )

        self.writer = BlogWriter()

        self.formatter = DOCXFormatter()

    # --------------------------------------------------------
    # PROCESS ONE CSV
    # --------------------------------------------------------

    def process_csv(
        self,
        filename
    ):

        print()
        print()
        print("#" * 80)
        print(f"PROCESSING: {filename}")
        print("#" * 80)

        df = self.reader.read_csv(
            filename
        )

        if df is None:

            print(
                f"SKIPPED: {filename}"
            )

            return None

        total = len(df)

        print(
            f"Total rows to process: {total}"
        )

        document = self.formatter.setup_document()

        self.formatter.add_title(
            document,
            filename
        )

        successful = 0
        failed = 0

        for position, (_, row) in enumerate(
            df.iterrows(),
            start=1
        ):

            print(
                f"Processing {position}/{total}"
            )

            try:

                record = row_to_record(
                    row
                )

                # Handle empty row
                if not record:

                    entry_name = (
                        f"Entry {position}"
                    )

                    paragraphs = [
                        (
                            f"{entry_name} is an entry "
                            f"recorded in the Goa tourism "
                            f"dataset."
                        ),
                        (
                            "The source row does not contain "
                            "substantial information, so no "
                            "additional facts have been added."
                        ),
                        (
                            "Travellers should refer to the "
                            "available source data for further "
                            "information."
                        )
                    ]

                else:

                    entry_name = get_entry_name(
                        record,
                        position
                    )

                    paragraphs = self.writer.generate(
                        filename,
                        position,
                        total,
                        record
                    )

                self.formatter.add_entry(
                    document,
                    position,
                    entry_name,
                    paragraphs
                )

                successful += 1

            except Exception as e:

                failed += 1

                print(
                    f"ERROR in row {position}: {e}"
                )

                # IMPORTANT:
                # Do not stop the whole CSV.
                # Add a safe fallback entry.

                entry_name = (
                    f"Entry {position}"
                )

                fallback = [
                    (
                        f"{entry_name} is a tourism-related "
                        f"entry in the Goa dataset."
                    ),
                    (
                        "The available row could not be "
                        "fully converted into blog content."
                    ),
                    (
                        "No information outside the CSV "
                        "record has been added."
                    )
                ]

                self.formatter.add_entry(
                    document,
                    position,
                    entry_name,
                    fallback
                )

        # ----------------------------------------------------
        # OUTPUT
        # ----------------------------------------------------

        os.makedirs(
            OUTPUT_FOLDER,
            exist_ok=True
        )

        base_name = os.path.splitext(
            filename
        )[0]

        output_path = os.path.join(
            OUTPUT_FOLDER,
            f"{base_name}_travel_blog.docx"
        )

        self.formatter.save(
            document,
            output_path
        )

        print()
        print(
            f"Completed: {filename}"
        )

        print(
            f"Rows: {total}"
        )

        print(
            f"Successful: {successful}"
        )

        print(
            f"Fallback/failed: {failed}"
        )

        return output_path

    # --------------------------------------------------------
    # COMBINED DOCUMENT
    # --------------------------------------------------------

    def create_combined_document(
        self,
        generated_files
    ):

        print()
        print("=" * 80)
        print("CREATING COMBINED DOCUMENT")
        print("=" * 80)

        combined = self.formatter.setup_document()

        title_para = combined.add_paragraph()

        title_para.alignment = (
            WD_ALIGN_PARAGRAPH.CENTER
        )

        run = title_para.add_run(
            "Goa Travel Guide - "
            "Complete Travel Blog Collection"
        )

        run.bold = True
        run.font.size = Pt(24)

        subtitle = combined.add_paragraph()

        subtitle.alignment = (
            WD_ALIGN_PARAGRAPH.CENTER
        )

        subtitle.add_run(
            "Generated from all 7 CSV files"
        )

        combined.add_page_break()

        # Instead of copying raw XML,
        # regenerate content from CSVs into
        # the combined document.

        for filename in CSV_FILES:

            df = self.reader.read_csv(
                filename
            )

            if df is None:
                continue

            combined.add_heading(
                filename,
                level=1
            )

            combined.add_paragraph(
                f"This section contains "
                f"{len(df)} tourism entries "
                f"from {filename}."
            )

            combined.add_page_break()

            for position, (_, row) in enumerate(
                df.iterrows(),
                start=1
            ):

                try:

                    record = row_to_record(
                        row
                    )

                    entry_name = get_entry_name(
                        record,
                        position
                    )

                    if record:

                        paragraphs = (
                            self.writer.generate(
                                filename,
                                position,
                                len(df),
                                record
                            )
                        )

                    else:

                        paragraphs = [
                            f"{entry_name} is an entry "
                            f"recorded in the Goa tourism "
                            f"dataset.",
                            "The source row does not contain "
                            "substantial information.",
                            "No information outside the "
                            "available dataset has been added."
                        ]

                    self.formatter.add_entry(
                        combined,
                        position,
                        entry_name,
                        paragraphs
                    )

                except Exception as e:

                    print(
                        f"Combined document error in "
                        f"{filename}, row {position}: {e}"
                    )

        output_path = os.path.join(
            OUTPUT_FOLDER,
            "ALL_7_CSV_TRAVEL_BLOGS.docx"
        )

        self.formatter.save(
            combined,
            output_path
        )

        return output_path

    # --------------------------------------------------------
    # RUN ALL 7 CSVs
    # --------------------------------------------------------

    def generate_all(self):

        print()
        print("=" * 80)
        print("GOA CSV TO TRAVEL BLOG GENERATOR")
        print("=" * 80)

        print()
        print("API: NONE")
        print("Every CSV row will be processed.")
        print("Every CSV gets its own DOCX.")
        print()

        generated_files = []

        for filename in CSV_FILES:

            try:

                result = self.process_csv(
                    filename
                )

                if result:

                    generated_files.append(
                        result
                    )

            except KeyboardInterrupt:

                print()
                print(
                    "Process stopped by user."
                )

                break

            except Exception as e:

                print()
                print(
                    f"ERROR processing {filename}: {e}"
                )

                print(
                    "Moving to next CSV..."
                )

        # ----------------------------------------------------
        # FINAL SUMMARY
        # ----------------------------------------------------

        print()
        print("=" * 80)
        print("GENERATION FINISHED")
        print("=" * 80)

        print()
        print(
            f"CSV files requested: {len(CSV_FILES)}"
        )

        print(
            f"DOCX files created: {len(generated_files)}"
        )

        print()

        for path in generated_files:

            print(
                f"✓ {path}"
            )

        print()
        print(
            f"All output is inside: {OUTPUT_FOLDER}"
        )

        print()
        print(
            "API-free generation completed."
        )


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    generator = TravelBlogGenerator()

    generator.generate_all()