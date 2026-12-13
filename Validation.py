import re


# PASSWORD RULES
# Returns a list of (requirement text, True/False) for every password rule.
def get_password_requirements(password):
    return [
        ("At least 8 characters", len(password) >= 8),
        ("One uppercase letter", any(char.isupper() for char in password)),
        ("One lowercase letter", any(char.islower() for char in password)),
        ("One number", any(char.isdigit() for char in password)),
        ("One special character", any(not char.isalnum() for char in password)),
    ]


# Returns the first unmet password requirement as a message,
# or None if every requirement is met.
def check_password_strength(password):

    messages = [
        "Password must contain at least 8 characters.",
        "Password must contain an uppercase letter.",
        "Password must contain a lowercase letter.",
        "Password must contain a number.",
        "Password must contain a special character.",
    ]

    for (_, passed), message in zip(get_password_requirements(password), messages):
        if not passed:
            return message

    return None


# CONTACT DETAILS
EMAIL_PATTERN = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")


def is_valid_email(email):
    return EMAIL_PATTERN.match(email.strip()) is not None


# Removes spaces and dashes so "0917 123-4567" becomes "09171234567".
def clean_contact(contact):
    return re.sub(r"[\s\-()]", "", contact)


# A contact number has 7 to 15 digits and may start with "+".
def is_valid_contact(contact):
    return re.fullmatch(r"\+?\d{7,15}", clean_contact(contact)) is not None


# MONEY
def money(value):
    return f"₱{value:,.2f}"


# Hides all but the last four characters (used for card numbers).
def mask_reference(reference):
    digits = reference.strip()

    if len(digits) <= 4:
        return digits

    return "•" * (len(digits) - 4) + digits[-4:]


# DATES
# Turns "2026-12-07 14:30:05" into "December 7, 2026, 2:30 PM".
def pretty_date(text, with_time=True):
    from datetime import datetime

    if not text:
        return "-"

    try:
        moment = datetime.strptime(text[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return text

    result = f"{moment.strftime('%B')} {moment.day}, {moment.year}"

    if with_time:
        hour = moment.hour % 12 or 12
        result += f", {hour}:{moment.minute:02d} {moment.strftime('%p')}"

    return result
