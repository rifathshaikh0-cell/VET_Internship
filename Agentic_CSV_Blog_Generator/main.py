import os

from dotenv import load_dotenv

from agents.csv_reader import CSVReaderAgent
from agents.planner import PlannerAgent
from agents.data_selector import DataSelectorAgent
from agents.prompt_builder import PromptBuilderAgent
from agents.writer import WriterAgent
from agents.review_agent import ReviewAgent
from agents.formatter_agent import FormatterAgent


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# ============================================================
# CHECK API KEY
# ============================================================

if not GEMINI_API_KEY:

    print("✗ GEMINI_API_KEY not found.")
    print("Please add GEMINI_API_KEY to your .env file.")

    raise SystemExit(1)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

DATA_FOLDER = os.path.join(
    BASE_DIR,
    "Data"
)

OUTPUT_FOLDER = os.path.join(
    BASE_DIR,
    "output"
)

OUTPUT_FILE = os.path.join(
    OUTPUT_FOLDER,
    "generated_blog.md"
)

DOCX_FILE = os.path.join(
    OUTPUT_FOLDER,
    "generated_blog.docx"
)


# ============================================================
# CREATE OUTPUT FOLDER
# ============================================================

os.makedirs(
    OUTPUT_FOLDER,
    exist_ok=True
)


# ============================================================
# HEADER
# ============================================================

print("=" * 60)
print("AGENTIC CSV TO BLOG GENERATOR")
print("=" * 60)
print()

print("✓ Gemini API key loaded from .env")


# ============================================================
# 1. CSV READER AGENT
# ============================================================

print("\nStarting CSV Reader Agent...")

reader = CSVReaderAgent(
    data_folder=DATA_FOLDER
)

datasets = reader.load_all_csvs()


if not datasets:

    print("✗ No datasets available.")

    raise SystemExit(1)


print(
    f"\n✓ {len(datasets)} datasets loaded successfully."
)

# ============================================================
# BLOG REQUEST (AUTOMATIC — NO USER INPUT)
# ============================================================

user_request = (
    "Create a comprehensive Goa travel guide that covers all "
    "available information: places to visit, activities, food "
    "and restaurants, stays, events, and travel routes. Include "
    "as many relevant highlights as possible from every dataset."
)
# ============================================================
# 2. PLANNER AGENT
# ============================================================

planner = PlannerAgent(
    api_key=GEMINI_API_KEY
)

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
# DISPLAY PLAN
# ============================================================

print("\n")
print("=" * 60)
print("BLOG PLAN")
print("=" * 60)
print()

print(
    f"Title: {plan.get('title', 'Untitled')}"
)

print()

print("Sections:")

for section in plan.get("sections", []):

    print()

    print(
        f"{section.get('section_number', '')}. "
        f"{section.get('title', '')}"
    )

    print(
        f"   Purpose: "
        f"{section.get('purpose', '')}"
    )

    print(
        f"   Data Sources: "
        f"{section.get('data_sources', '')}"
    )


# ============================================================
# 3. DATA SELECTION AGENT
# ============================================================

print("\nStarting Data Selection Agent...")

selector = DataSelectorAgent(
    default_limit=50
)

selected_datasets = selector.select_for_plan(
    datasets,
    plan
)


if not selected_datasets:

    print("✗ Data selection failed.")

    raise SystemExit(1)


print(
    "\n✓ Relevant data selected successfully."
)


# ============================================================
# 4. REVIEW AGENT (reviews the plan + selected data BEFORE writing)
# ============================================================

print("\nStarting Review Agent...")

reviewer = ReviewAgent(
    api_key=GEMINI_API_KEY
)

review = reviewer.review_data(
    plan,
    selected_datasets
)


if not review:

    print("✗ Review failed.")

    raise SystemExit(1)


print(
    "✓ Data reviewed successfully."
)


# ============================================================
# DISPLAY REVIEW
# ============================================================

print("\n")
print("=" * 60)
print("DATA REVIEW")
print("=" * 60)
print()

reviewer.print_review(
    review
)


# ============================================================
# 5. PROMPT BUILDER (folds the review's findings into the final prompt)
# ============================================================

print("\nStarting Prompt Builder...")

prompt_builder = PromptBuilderAgent()

prompt = prompt_builder.build_prompt(
    plan,
    selected_datasets,
    review
)


if not prompt:

    print("✗ Prompt building failed.")

    raise SystemExit(1)


print(
    "✓ Final writing prompt created."
)


# ============================================================
# 6. WRITER AGENT
# ============================================================

writer = WriterAgent(
    api_key=GEMINI_API_KEY
)

blog = writer.write_blog_from_prompt(
    prompt
)


if not blog:

    print("✗ Blog generation failed.")

    raise SystemExit(1)


print(
    "✓ Blog generated successfully."
)


# ============================================================
# 7. FORMATTER AGENT
# ============================================================

print("\nStarting Formatter Agent...")

formatter = FormatterAgent(
    output_folder=OUTPUT_FOLDER
)

try:

    formatted_result = formatter.create_docx(
        blog,
        filename=os.path.basename(DOCX_FILE)
    )

except ValueError as e:

    print(f"✗ Blog formatting failed: {e}")

    raise SystemExit(1)


print(
    "✓ Blog formatted successfully."
)


# ============================================================
# 8. SAVE MARKDOWN BLOG
# ============================================================

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as file:

    file.write(blog)


print("\n")
print("=" * 60)
print("OUTPUT FILES")
print("=" * 60)
print()

print("✓ Markdown:")
print(
    OUTPUT_FILE
)

print()

print("✓ DOCX:")
print(
    DOCX_FILE
)


# ============================================================
# COMPLETED
# ============================================================

print("\n")
print("=" * 60)
print("WORKFLOW COMPLETED")
print("=" * 60)
print()

print(
    "✓ CSV Reader"
)

print(
    "✓ Planner"
)

print(
    "✓ Data Selector"
)

print(
    "✓ Prompt Builder"
)

print(
    "✓ Writer"
)

print(
    "✓ Review"
)

print(
    "✓ Formatter"
)

print()
print(
    "Process finished successfully."
)