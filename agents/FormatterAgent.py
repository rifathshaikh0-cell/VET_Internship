class FormatterAgent:

    def clean_text(self, text):

        text = text.replace("***", "")
        text = text.replace("**", "")
        text = text.replace("###", "")
        text = text.replace("##", "")
        text = text.replace("`", "")

        return text.strip()

    def create_docx(
        self,
        title,
        sections,
        output_path
    ):

        document = Document()

        # Title
        title_paragraph = document.add_paragraph()

        title_run = title_paragraph.add_run(
            title
        )

        title_run.bold = True
        title_run.font.size = Pt(26)

        # Introduction
        intro = document.add_paragraph()

        intro.add_run(
            "Explore Goa through the places, "
            "activities, food, events, stays and "
            "travel information available in the "
            "provided travel data."
        )

        for section in sections:

            document.add_heading(
                section["heading"],
                level=1
            )

            clean_content = self.clean_text(
                section["content"]
            )

            # Split content into paragraphs
            paragraphs = clean_content.split("\n")

            for paragraph in paragraphs:

                paragraph = paragraph.strip()

                if not paragraph:
                    continue

                document.add_paragraph(
                    paragraph
                )

        document.save(output_path)

        print(
            f"\nDOCX created successfully:"
            f"\n{output_path}"
        )