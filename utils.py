import re

# الحروف الأبجدية: أ ب ج د ه و ز ح ط ي ك ل م ن س ع ف ص ق ر ش ت ث خ ذ ض ظ غ
_ABJAD_LETTERS = [
    "أ", "ب", "ج", "د", "ه", "و", "ز", "ح", "ط",
    "ي", "ك", "ل", "م", "ن", "س", "ع", "ف", "ص",
    "ق", "ر", "ش", "ت", "ث", "خ", "ذ", "ض", "ظ", "غ"
]


def _num_to_abjad(number: int) -> str:
    """Convert a 1-based section number to its Abjad letter."""
    if 1 <= number <= len(_ABJAD_LETTERS):
        return _ABJAD_LETTERS[number - 1]
    return str(number)  # fallback: keep as-is


def convert_section_numbers(text: str) -> str:
    """
    Replace every occurrence of a section number that appears after a dash
    (with optional surrounding spaces) with the corresponding Abjad letter.

    Examples:
        "الصف الثامن-3"   -> "الصف الثامن-ج"
        "الصف التاسع - 1" -> "الصف التاسع - أ"
    """
    def _replace(m):
        return m.group(1) + _num_to_abjad(int(m.group(2)))

    # Match a dash (with optional spaces) followed by one or more digits
    return re.sub(r'(-\s*)(\d+)', _replace, text)


def convert_to_arabic_abjad(text: str, words_to_replace: dict = None) -> str:
    """Build a sheet/room label from a raw class name, converting section numbers."""
    if words_to_replace is None:
        words_to_replace = {}

    for old_word, new_word in words_to_replace.items():
        text = text.replace(old_word, new_word)

    return convert_section_numbers(text.strip())


def format_class_display_name(text: str) -> str:
    """
    Format class name by:
    1. Converting section numbers to Abjad letters
    2. Replacing dash with parentheses format
    
    Examples:
        "الصف العاشر-1"     -> "الصف العاشر ( أ )"
        "الصف التاسع - 3"   -> "الصف التاسع ( ج )"
        "قاعة الصف العاشر - الصف التاسع-أ" -> "قاعة الصف العاشر ( الصف التاسع ( أ ) )"
    """
    # First convert numbers to Abjad
    text = convert_section_numbers(text)
    
    # Split by dash (with optional spaces around it)
    parts = re.split(r'\s*-\s*', text)
    
    if len(parts) == 1:
        # No dashes, return as-is
        return text.strip()
    
    # Join parts with parentheses format
    # For 2 parts: "A - B" → "A ( B )"
    # For 3+ parts: "A - B - C" → "A ( B ( C ) )"
    result = parts[0]
    for part in parts[1:]:
        result += f" ( {part}"
    
    # Add closing parentheses for each dash
    result += " )" * (len(parts) - 1)
    
    return result.strip()