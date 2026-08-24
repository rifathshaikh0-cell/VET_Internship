"""
DOCX formatting utilities for the CSV Travel Blog Generator.

Creates clean travel blog DOCX files with:

- Main Blog Title
- Highlighted main item names
- Clean category/location/details
- Natural description paragraphs
- No visible Markdown symbols such as **
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor


# ============================================================
# DATA MODELS
# ============================================================

@dataclass
class BlogSection:
    heading: str
    body: str


@dataclass
class Blog:
    title: str
    intro: str = ""
    sections: list[BlogSection] = field(default_factory=list)
    conclusion: str = ""


# ============================================================
# COLORS
# ============================================================

TITLE_COLOR = RGBColor(0x1F, 0x5C, 0x4A)

MAIN_NAME_COLOR = RGBColor(0x00, 0x70, 0xC0)


# ============================================================
# CLEAN MARKDOWN TEXT
# ============================================================

def clean_markdown(text: str) -> str:
    """
    Remove simple Markdown symbols.

    Example:

    **Category:** Water Sports

    becomes:

    Category: Water Sports
    """

    if not text:
        return ""

    text = text.strip()

    # Remove bold markers
    text = text.replace("**", "")

    # Remove italic markers when used alone
    text = re.sub(
        r"(?<!\*)\*(.*?)\*(?!\*)",
        r"\1",
        text,
    )

    return text


# ============================================================
# MARKDOWN PARSER
# ============================================================

def parse_markdown_blog(
    text: str,
    fallback_title: str = "Travel Blog",
) -> Blog:
    """
    Parse Markdown-style blog text.

    Supported structure:

    # Main Blog Title

    Introduction...

    ## Section Name

    ### Main Item Name

    Category: ...
    Location: ...
    Description...
    """

    text = text.strip()

    if not text:
        return Blog(title=fallback_title)

    lines = text.splitlines()

    title = fallback_title
    body_start = 0

    # --------------------------------------------------------
    # MAIN TITLE
    # --------------------------------------------------------

    if lines and lines[0].strip().startswith("# "):

        title = clean_markdown(
            lines[0].strip()[2:]
        )

        body_start = 1

    elif lines:

        first = lines[0].strip()

        if len(first) < 120:

            title = clean_markdown(
                first.lstrip("#").strip()
            )

            body_start = 1

    remaining = "\n".join(
        lines[body_start:]
    ).strip()

    # --------------------------------------------------------
    # SPLIT USING ## HEADINGS
    # --------------------------------------------------------

    chunks = re.split(
        r"\n(?=##\s+(?!#))",
        remaining,
    )

    intro = ""

    sections: list[BlogSection] = []

    for chunk in chunks:

        chunk = chunk.strip()

        if not chunk:
            continue

        if chunk.startswith("## "):

            heading_line, _, rest = chunk.partition(
                "\n"
            )

            heading = clean_markdown(
                heading_line[3:].strip()
            )

            sections.append(
                BlogSection(
                    heading=heading,
                    body=rest.strip(),
                )
            )

        else:

            intro = chunk

    # --------------------------------------------------------
    # DETECT CONCLUSION
    # --------------------------------------------------------

    conclusion = ""

    if sections:

        last_heading = (
            sections[-1]
            .heading
            .lower()
            .strip()
        )

        if last_heading in {
            "conclusion",
            "final thoughts",
            "wrapping up",
        }:

            conclusion = sections[-1].body

            sections = sections[:-1]

    return Blog(
        title=title,
        intro=intro,
        sections=sections,
        conclusion=conclusion,
    )


# ============================================================
# ADD MAIN ITEM NAME
# ============================================================

def add_main_name(
    doc: Document,
    name: str,
) -> None:
    """
    Add highlighted Place / Activity / Stay / Food / Event name.
    """

    name = clean_markdown(name)

    paragraph = doc.add_paragraph()

    paragraph.paragraph_format.space_before = Pt(
        14
    )

    paragraph.paragraph_format.space_after = Pt(
        8
    )

    run = paragraph.add_run(
        name
    )

    run.bold = True

    run.font.size = Pt(
        14
    )

    run.font.color.rgb = MAIN_NAME_COLOR


# ============================================================
# ADD NORMAL TEXT
# ============================================================

def add_normal_paragraph(
    doc: Document,
    text: str,
) -> None:
    """
    Add normal paragraph text.
    """

    text = clean_markdown(text)

    if not text:
        return

    paragraph = doc.add_paragraph(
        text
    )

    paragraph.paragraph_format.space_after = Pt(
        8
    )


# ============================================================
# ADD BODY CONTENT
# ============================================================

def add_formatted_body(
    doc: Document,
    body: str,
) -> None:
    """
    Format the blog body.

    Detects:

    ### Surfing Lessons at Ashvem Beach

    Category: Water Sports

    Location: Ashvem Beach Front

    Description paragraph...

    Duration: 2 hours
    """

    if not body:
        return

    lines = body.splitlines()

    paragraph_lines = []


    def flush_paragraph() -> None:

        if not paragraph_lines:
            return

        text = " ".join(
            line.strip()
            for line in paragraph_lines
            if line.strip()
        ).strip()

        paragraph_lines.clear()

        if not text:
            return

        add_normal_paragraph(
            doc,
            text,
        )


    for line in lines:

        stripped = line.strip()

        # ----------------------------------------------------
        # EMPTY LINE
        # ----------------------------------------------------

        if not stripped:

            flush_paragraph()

            continue

        # ----------------------------------------------------
        # ### MAIN ITEM NAME
        # ----------------------------------------------------

        if stripped.startswith("### "):

            flush_paragraph()

            item_name = clean_markdown(
                stripped[4:].strip()
            )

            add_main_name(
                doc,
                item_name,
            )

            continue

        # ----------------------------------------------------
        # ## SUB HEADING
        # ----------------------------------------------------

        if (
            stripped.startswith("## ")
            and not stripped.startswith("### ")
        ):

            flush_paragraph()

            heading = clean_markdown(
                stripped[3:].strip()
            )

            heading_paragraph = doc.add_paragraph()

            heading_run = heading_paragraph.add_run(
                heading
            )

            heading_run.bold = True

            heading_run.font.size = Pt(
                15
            )

            heading_run.font.color.rgb = MAIN_NAME_COLOR

            heading_paragraph.paragraph_format.space_before = (
                Pt(12)
            )

            heading_paragraph.paragraph_format.space_after = (
                Pt(8)
            )

            continue

        # ----------------------------------------------------
        # BULLET LIST
        # ----------------------------------------------------

        if stripped.startswith(
            ("- ", "* ")
        ):

            flush_paragraph()

            bullet_text = clean_markdown(
                stripped.lstrip("-*").strip()
            )

            doc.add_paragraph(
                bullet_text,
                style="List Bullet",
            )

            continue

        # ----------------------------------------------------
        # NORMAL TEXT
        # ----------------------------------------------------

        paragraph_lines.append(
            stripped
        )

    flush_paragraph()


# ============================================================
# SAVE BLOG AS DOCX
# ============================================================

def save_blog_as_docx(
    blog: Blog,
    output_path: str,
) -> str:
    """
    Create and save the formatted DOCX blog.
    """

    output_directory = (
        os.path.dirname(output_path)
        or "."
    )

    os.makedirs(
        output_directory,
        exist_ok=True,
    )

    doc = Document()

    # ========================================================
    # NORMAL DOCUMENT STYLE
    # ========================================================

    normal = doc.styles["Normal"]

    normal.font.name = "Calibri"

    normal.font.size = Pt(
        11
    )

    # ========================================================
    # MAIN BLOG TITLE
    # ========================================================

    title_paragraph = doc.add_paragraph()

    title_paragraph.alignment = (
        WD_ALIGN_PARAGRAPH.CENTER
    )

    title_paragraph.paragraph_format.space_after = (
        Pt(18)
    )

    title_run = title_paragraph.add_run(
        clean_markdown(blog.title)
    )

    title_run.bold = True

    title_run.font.size = Pt(
        22
    )

    title_run.font.color.rgb = TITLE_COLOR

    # ========================================================
    # INTRODUCTION
    # ========================================================

    if blog.intro:

        intro_parts = blog.intro.split(
            "\n\n"
        )

        for para in intro_parts:

            para = para.strip()

            if para:

                add_normal_paragraph(
                    doc,
                    para,
                )

    # ========================================================
    # BLOG SECTIONS
    # ========================================================

    for section in blog.sections:

        section_heading = clean_markdown(
            section.heading
        )

        # ----------------------------------------------------
        # CHECK IF SECTION HEADING IS A MAIN ITEM
        # ----------------------------------------------------

        # If the body already contains ### item names,
        # this heading acts as a category/section heading.
        if "### " in section.body:

            section_paragraph = doc.add_paragraph()

            section_paragraph.paragraph_format.space_before = (
                Pt(14)
            )

            section_paragraph.paragraph_format.space_after = (
                Pt(10)
            )

            section_run = section_paragraph.add_run(
                section_heading
            )

            section_run.bold = True

            section_run.font.size = Pt(
                17
            )

            section_run.font.color.rgb = TITLE_COLOR

        else:

            # If each BlogSection itself represents one item,
            # highlight its heading as the main name.
            add_main_name(
                doc,
                section_heading,
            )

        # ----------------------------------------------------
        # SECTION BODY
        # ----------------------------------------------------

        add_formatted_body(
            doc,
            section.body,
        )

    # ========================================================
    # FINAL THOUGHTS
    # ========================================================

    if blog.conclusion:

        final_paragraph = doc.add_paragraph()

        final_paragraph.paragraph_format.space_before = (
            Pt(16)
        )

        final_run = final_paragraph.add_run(
            "Final Thoughts"
        )

        final_run.bold = True

        final_run.font.size = Pt(
            16
        )

        final_run.font.color.rgb = TITLE_COLOR

        for para in blog.conclusion.split(
            "\n\n"
        ):

            para = para.strip()

            if para:

                add_normal_paragraph(
                    doc,
                    para,
                )

    # ========================================================
    # SAVE FILE
    # ========================================================

    doc.save(
        output_path
    )

    return output_path