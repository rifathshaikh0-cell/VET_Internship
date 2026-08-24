import os
import re
from dotenv import load_dotenv
from docx import Document

from agents.csv_reader import CSVReaderAgent
from agents.planner import PlannerAgent
from agents.data_selector import DataSelectorAgent
from agents.writer import WriterAgent
from datetime import datetime

# ============================================================
# LOAD ENVIRONMENT
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

ENV_FILE = os.path.join(
    BASE_DIR,
    "../.env"
)

load_dotenv(ENV_FILE)

GEMINI_API_KEY = os.getenv(
    "GEMINI_API_KEY"
)

if not GEMINI_API_KEY:

    print(
        "✗ GEMINI_API_KEY not found in .env"
    )

    print(
        f"Expected location:\n{ENV_FILE}"
    )

    raise SystemExit(1)


# ============================================================
# PROJECT PATHS
# ============================================================

# testing.py is directly inside:
# Agentic_CSV_Blog_Generator

PROJECT_DIR = BASE_DIR

# CSV files are inside:
# Agentic_CSV_Blog_Generator/Data

DATA_FOLDER = os.path.join(
    PROJECT_DIR,
    "../Data"
)


# ============================================================
# TESTING OUTPUT PATH
# ============================================================

# This creates:
#
# Agentic_CSV_Blog_Generator
# │
# ├── testing.py
# │
# └── testing
#     └── output
#
# automatically.

TESTING_FOLDER = os.path.join(
    PROJECT_DIR,
    ""
)

OUTPUT_FOLDER = os.path.join(
    TESTING_FOLDER,
    "output"

)

# NOTE:
# OUTPUT_FILE is no longer fixed here.
# It is built later from the user's request + a timestamp,
# so every run saves its own separate .docx file instead
# of overwriting the previous one.


# ============================================================
# HEADER
# ============================================================

print("=" * 60)
print("AGENTIC CSV TO BLOG GENERATOR")
print("=" * 60)

print(
    "\n✓ Gemini API key loaded from .env"
)


# ============================================================
# BLOG REQUEST
# ============================================================

print("\n")
print("=" * 60)
print("BLOG REQUEST")
print("=" * 60)

user_request = input(
    "\nWhat should this blog be about?\n> "
).strip()

if not user_request:

    print(
        "\n✗ Blog request cannot be empty."
    )

    raise SystemExit(1)


# ============================================================
# BUILD A UNIQUE OUTPUT FILENAME FOR THIS REQUEST
# ============================================================

# Turn the user's request into a short, filesystem-safe slug,
# e.g. "LIST TOP 10 WATERFALL OF GOA" -> "list_top_10_waterfall_of_goa"

def slugify(text, max_length=50):

    text = text.strip().lower()

    text = re.sub(
        r"[^a-z0-9]+",
        "_",
        text
    )

    text = text.strip("_")

    return text[:max_length] if text else "blog"


REQUEST_SLUG = slugify(user_request)

TIMESTAMP = datetime.now().strftime(
    "%Y%m%d_%H%M%S"
)

OUTPUT_FILE = os.path.join(
    OUTPUT_FOLDER,
    f"generated_blog_{REQUEST_SLUG}_{TIMESTAMP}.docx"
)


# ============================================================
# CSV READER AGENT
# ============================================================

print(
    "\nStarting CSV Reader Agent..."
)

reader = CSVReaderAgent(
    data_folder=DATA_FOLDER
)

datasets = reader.load_all_csvs()

if not datasets:

    print(
        "\n✗ No datasets were loaded."
    )

    raise SystemExit(1)

print(
    f"\n✓ {len(datasets)} datasets loaded successfully."
)


# ============================================================
# PLANNER AGENT
# ============================================================

print(
    "\nStarting Planner Agent..."
)

planner = PlannerAgent(
    api_key=GEMINI_API_KEY
)

# IMPORTANT:
# Existing planner is NOT changed.
plan = planner.create_plan(
    user_request,
    datasets
)

if not plan:

    print(
        "\n✗ Planner failed."
    )

    raise SystemExit(1)


# ============================================================
# DATA SELECTION AGENT
# ============================================================

print(
    "\nStarting Data Selection Agent..."
)

selector = DataSelectorAgent(
    default_limit=50
)

selected_datasets = selector.select_for_plan(
    datasets,
    plan
)

if not selected_datasets:

    print(
        "\n✗ Data Selection failed."
    )

    raise SystemExit(1)

print(
    "\n✓ Relevant data selected successfully."
)


# ============================================================
# WRITER AGENT
# ============================================================

print(
    "\nStarting Writer Agent..."
)

writer = WriterAgent(
    api_key=GEMINI_API_KEY
)

blog = writer.write_blog(
    plan,
    selected_datasets
)

if not blog:

    print(
        "\n✗ Blog generation failed."
    )

    raise SystemExit(1)


# ============================================================
# DISPLAY GENERATED BLOG
# ============================================================

print("\n")
print("=" * 60)
print("GENERATED BLOG")
print("=" * 60)

print("\n")
print(blog)


# ============================================================
# CREATE TESTING/OUTPUT FOLDER
# ============================================================

os.makedirs(
    OUTPUT_FOLDER,
    exist_ok=True
)

print()
print(
    f"✓ Output folder ready:\n{OUTPUT_FOLDER}"
)


# ============================================================
# CREATE WORD DOCUMENT
# ============================================================

document = Document()

# Split generated blog into lines
lines = blog.splitlines()

for line in lines:

    line = line.strip()

    # --------------------------------------------------------
    # EMPTY LINE
    # --------------------------------------------------------

    if not line:
        continue


    # --------------------------------------------------------
    # MAIN HEADING
    # Example:
    # # Goa Travel Guide
    # --------------------------------------------------------

    if line.startswith("# "):

        document.add_heading(
            line[2:].strip(),
            level=1
        )


    # --------------------------------------------------------
    # SECTION HEADING
    # Example:
    # ## Best Places in Goa
    # --------------------------------------------------------

    elif line.startswith("## "):

        document.add_heading(
            line[3:].strip(),
            level=2
        )


    # --------------------------------------------------------
    # SUBSECTION HEADING
    # Example:
    # ### Beaches
    # --------------------------------------------------------

    elif line.startswith("### "):

        document.add_heading(
            line[4:].strip(),
            level=3
        )


    # --------------------------------------------------------
    # BULLET POINT
    # --------------------------------------------------------

    elif line.startswith("* "):

        document.add_paragraph(
            line[2:].strip(),
            style="List Bullet"
        )


    elif line.startswith("- "):

        document.add_paragraph(
            line[2:].strip(),
            style="List Bullet"
        )


    # --------------------------------------------------------
    # MARKDOWN TABLE
    # --------------------------------------------------------

    elif line.startswith("|"):

        # Ignore Markdown separator row
        if "---" in line:
            continue

        cells = [
            cell.strip()
            for cell in line.strip("|").split("|")
        ]

        if cells:

            paragraph = document.add_paragraph()

            paragraph.add_run(
                " | ".join(cells)
            )


    # --------------------------------------------------------
    # NORMAL PARAGRAPH
    # --------------------------------------------------------

    else:

        document.add_paragraph(
            line
        )


# ============================================================
# SAVE WORD DOCUMENT
# ============================================================

document.save(
    OUTPUT_FILE
)


# ============================================================
# SUCCESS MESSAGE
# ============================================================

print()
print("=" * 60)
print("BLOG SAVED SUCCESSFULLY")
print("=" * 60)

print(
    f"\nWord document saved at:\n{OUTPUT_FILE}"
)

print()
print(
    "Final folder structure:"
)

print(
    """
Agentic_CSV_Blog_Generator
│
├── testing.py
│
└── testing
    └── output
        └── generated_blog_<your_request>_<timestamp>.docx
"""
)