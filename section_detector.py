import pymupdf
import re

doc = pymupdf.open("./article.pdf")

text = ""
for page in doc:
    text += page.get_text()

lines = text.split("\n")

def detect_style(lines):
    for i, line in enumerate(lines):
        stripped = line.strip()
        next_line = lines[i + 1].strip() if i + 1 < len(lines) else ""
        if re.match(r'^\d+\.$', stripped) and next_line.isupper():
            return "allcaps"
        if re.match(r'^\d+\s+[A-Z][a-z]', stripped):
            return "titlecase"
    return "titlecase"

style = detect_style(lines)
print(f"Detected style: {style}\n")

filtered_matches = ["abstract\n"]
counter = 1

for i, line in enumerate(lines):
    stripped = line.strip()
    next_line = lines[i + 1].strip() if i + 1 < len(lines) else ""

    if style == "allcaps":
        if re.match(rf'^{counter}\.$', stripped) and next_line.isupper():
            heading = stripped + "\n" + next_line + "\n"
            filtered_matches.append(heading)
            counter += 1

    elif style == "titlecase":
        combined = stripped + " " + next_line
        if re.match(rf'^{counter}\s+[A-Z][a-z]', combined):
            heading = stripped + "\n" + next_line + "\n"
            filtered_matches.append(heading)
            counter += 1

# find references/bibliography position as cutoff, don't add to sections
text_lower = text.lower()
cutoff = len(text_lower)
for pat in [r'\breferences\b', r'\bbibliography\b']:
    ref_match = re.search(pat, text_lower)
    if ref_match:
        cutoff = ref_match.start()
        break

print("Extracted headings:")
for h in filtered_matches:
    print(repr(h))

sections = {}
for i in range(len(filtered_matches)):
    start = text_lower.find(filtered_matches[i].lower())
    end = text_lower.find(filtered_matches[i + 1].lower()) if i + 1 < len(filtered_matches) else cutoff

    if end <= start:
        end = cutoff

    # skip if this section is references/bibliography itself
    section_name = re.sub(r'\s+', ' ', filtered_matches[i]).strip()
    if re.search(r'\b(references|bibliography)\b', section_name, re.IGNORECASE):
        continue

    section_content = re.sub(r'\s+', ' ', text_lower[start:end]).strip()
    section_content = section_content.replace(section_name.lower(), '', 1).strip()

    sections[section_name] = section_content

for key, value in sections.items():
    print(f"Section: {key}")
    print(f"Content: {len(value)} characters\n")