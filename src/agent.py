from crewai import Agent


def create_blog_agent():
    blog_agent = Agent(
        role="Professional Blog Writer",
        goal="Create clear, engaging and well-structured blog content from CSV data.",
        backstory=(
            "You are an experienced travel and content writer. "
            "You transform structured travel information into useful, "
            "readable and engaging blog content."
        ),
        verbose=True
    )

    return blog_agent