import json


class PlannerAgent:

    def __init__(self):
        pass

    def create_plan(self, summaries):

        sections = []

        # Places
        if "places_info_clean" in summaries:

            sections.append({
                "heading": "Places to Explore",
                "category": "places_info_clean"
            })

        # Activities
        if "activities_info" in summaries:

            sections.append({
                "heading": "Things to Do",
                "category": "activities_info"
            })

        # Events
        if "Events_info" in summaries:

            sections.append({
                "heading": "Events and Experiences",
                "category": "Events_info"
            })

        # Food
        if "food_info" in summaries:

            sections.append({
                "heading": "Food and Dining",
                "category": "food_info"
            })

        # Stays
        if "stay info" in summaries:

            sections.append({
                "heading": "Where to Stay",
                "category": "stay info"
            })

        # Travel routes
        if "travel_route_clean" in summaries:

            sections.append({
                "heading": "Getting Around",
                "category": "travel_route_clean"
            })

        # Reviews
        if "reviews_clean" in summaries:

            sections.append({
                "heading": "Visitor Experiences",
                "category": "reviews_clean"
            })

        plan = {
            "title": "Goa Travel Guide",
            "introduction": (
                "A travel guide based on the available "
                "tourism data."
            ),
            "sections": sections
        }

        return plan

    def display_plan(self, plan):

        print("\n")
        print("=" * 60)
        print("BLOG PLAN")
        print("=" * 60)

        print(
            f"\nTitle: {plan['title']}"
        )

        print("\nSections:")

        for number, section in enumerate(
            plan["sections"],
            start=1
        ):

            print(
                f"{number}. "
                f"{section['heading']} "
                f"({section['category']})"
            )