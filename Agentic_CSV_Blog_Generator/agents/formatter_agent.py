import os
from docx import Document
from docx.shared import Pt


class FormatterAgent:

    def __init__(self, output_folder="output"):
        self.output_folder = output_folder

        os.makedirs(
            self.output_folder,
            exist_ok=True
        )

    # ============================================================
    # FORMAT BLOG INTO DOCX
    # ============================================================

    def create_docx(self, blog_text, filename="travel_blog.docx"):

        if not blog_text or not blog_text.strip():
            raise ValueError(
                "Cannot create DOCX because blog content is empty."
            )

        document = Document()

        # --------------------------------------------------------
        # DEFAULT FONT
        # --------------------------------------------------------

        styles = document.styles

        normal_style = styles["Normal"]
        normal_style.font.name = "Arial"
        normal_style.font.size = Pt(11)

        # --------------------------------------------------------
        # PROCESS BLOG
        # --------------------------------------------------------

        lines = blog_text.splitlines()

        title_added = False

        for line in lines:

            line = line.strip()

            if not line:
                continue

            # ----------------------------------------------------
            # MARKDOWN TITLE
            # ----------------------------------------------------

            if line.startswith("# "):

                title = line[2:].strip()

                document.add_heading(
                    title,
                    level=0
                )

                title_added = True

            # ----------------------------------------------------
            # MARKDOWN HEADING
            # ----------------------------------------------------

            elif line.startswith("## "):

                heading = line[3:].strip()

                document.add_heading(
                    heading,
                    level=1
                )

            # ----------------------------------------------------
            # SMALLER HEADING
            # ----------------------------------------------------

            elif line.startswith("### "):

                heading = line[4:].strip()

                document.add_heading(
                    heading,
                    level=2
                )

            # ----------------------------------------------------
            # BULLET POINT
            # ----------------------------------------------------

            elif line.startswith("- ") or line.startswith("* "):

                bullet = line[2:].strip()

                document.add_paragraph(
                    bullet,
                    style="List Bullet"
                )

            # ----------------------------------------------------
            # NUMBERED POINT
            # ----------------------------------------------------

            elif (
                len(line) > 2
                and line[0].isdigit()
                and ". " in line[:4]
            ):

                number_end = line.find(". ")

                text = line[number_end + 2:].strip()

                document.add_paragraph(
                    text,
                    style="List Number"
                )

            # ----------------------------------------------------
            # NORMAL PARAGRAPH
            # ----------------------------------------------------

            else:

                document.add_paragraph(line)

        # --------------------------------------------------------
        # ADD TITLE IF BLOG DID NOT HAVE ONE
        # --------------------------------------------------------

        if not title_added:

            first_paragraph = document.paragraphs[0]

            first_text = first_paragraph.text.strip()

            if first_text:

                first_paragraph.style = (
                    document.styles["Title"]
                )

        # --------------------------------------------------------
        # SAVE FILE
        # --------------------------------------------------------

        filepath = os.path.join(
            self.output_folder,
            filename
        )

        document.save(filepath)

        return filepath