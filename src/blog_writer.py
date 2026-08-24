from __future__ import annotations

from jinja2 import Template


GENERAL_TEMPLATE = """
# {{ title }}

{% for row in records %}

## {{ row.get(display_column, "Information") }}

{% for key, value in row.items() %}
{% if value|string|trim %}
**{{ key }}:** {{ value }}
{% endif %}
{% endfor %}

{% endfor %}
"""


def find_column(
    records,
    possible_names
):

    if not records:
        return None

    columns = records[0].keys()

    # Exact match
    for name in possible_names:

        for column in columns:

            if str(column).strip().lower() == name.lower():

                return column

    # Partial match
    for name in possible_names:

        for column in columns:

            if name.lower() in str(column).lower():

                return column

    return None


def get_title_and_column(
    category,
    records
):

    if category == "activities":

        title = "Goa Activities Guide"

        column = find_column(
            records,
            [
                "activity_name",
                "activity name",
                "name",
                "place_name"
            ]
        )

    elif category == "events":

        title = "Goa Events Guide"

        column = find_column(
            records,
            [
                "event_name",
                "event name",
                "name"
            ]
        )

    elif category == "food":

        title = "Goa Food Guide"

        column = find_column(
            records,
            [
                "Name",
                "name",
                "restaurant_name",
                "restaurant name"
            ]
        )

    elif category == "stay":

        title = "Goa Stay Guide"

        column = find_column(
            records,
            [
                "place_name",
                "place name",
                "name",
                "property_name",
                "hotel_name"
            ]
        )

    elif category == "places":

        title = "Goa Places Guide"

        column = find_column(
            records,
            [
                "place_name",
                "place name",
                "name"
            ]
        )

    elif category == "reviews":

        title = "Goa Reviews Guide"

        column = find_column(
            records,
            [
                "place_name",
                "place name",
                "name"
            ]
        )

    elif category == "travel":

        title = "Goa Travel Routes"

        column = find_column(
            records,
            [
                "place_name",
                "place name",
                "name"
            ]
        )

    else:

        title = "Goa Travel Guide"

        column = find_column(
            records,
            [
                "name",
                "place_name",
                "place name"
            ]
        )

    return title, column


def detect_category(
    csv_path
):

    filename = csv_path.lower()

    if "activities" in filename:
        return "activities"

    if "events" in filename:
        return "events"

    if "food" in filename:
        return "food"

    if "stay" in filename:
        return "stay"

    if "places" in filename:
        return "places"

    if "reviews" in filename:
        return "reviews"

    if "travel_route" in filename:
        return "travel"

    return "general"


def generate_blog(
    data,
    csv_path
):

    category = detect_category(
        csv_path
    )

    title, display_column = get_title_and_column(
        category,
        data.records
    )

    template = Template(
        GENERAL_TEMPLATE
    )

    result = template.render(
        title=title,
        records=data.records,
        display_column=display_column
        if display_column
        else ""
    )

    return result