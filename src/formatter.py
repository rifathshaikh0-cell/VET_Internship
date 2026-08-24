from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


TITLE_COLOR = RGBColor(
    0x1F, 0x4E, 0x3D
)

HEADING_COLOR = RGBColor(
    0x2E, 0x6B, 0x4F
)

BODY_FONT = "Calibri"


def _style_title(
    doc,
    text
):

    paragraph = doc.add_paragraph()

    run = paragraph.add_run(
        text
    )

    run.font.size = Pt(28)
    run.font.bold = True
    run.font.color.rgb = TITLE_COLOR
    run.font.name = BODY_FONT

    paragraph.alignment = (
        WD_ALIGN_PARAGRAPH.CENTER
    )

    paragraph.paragraph_format.space_after = Pt(18)


def _style_heading(
    doc,
    text
):

    paragraph = doc.add_paragraph()

    run = paragraph.add_run(
        text
    )

    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = HEADING_COLOR
    run.font.name = BODY_FONT

    paragraph.paragraph_format.space_before = Pt(16)
    paragraph.paragraph_format.space_after = Pt(6)


def _style_paragraph(
    doc,
    text
):

    paragraph = doc.add_paragraph()

    run = paragraph.add_run(
        text
    )

    run.font.size = Pt(11.5)
    run.font.name = BODY_FONT

    paragraph.paragraph_format.space_after = Pt(10)
    paragraph.paragraph_format.line_spacing = 1.25


def markdown_to_docx(
    markdown_text,
    output_path
):

    doc = Document()

    section = doc.sections[0]

    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)

    for raw_line in markdown_text.splitlines():

        line = raw_line.strip()

        if not line:
            continue

        if line.startswith("# "):

            _style_title(
                doc,
                line[2:].strip()
            )

        elif line.startswith("## "):

            _style_heading(
                doc,
                line[3:].strip()
            )

        elif line.startswith("### "):

            _style_heading(
                doc,
                line[4:].strip()
            )

        else:

            _style_paragraph(
                doc,
                line
            )

    doc.save(
        output_path
    )

    return output_path