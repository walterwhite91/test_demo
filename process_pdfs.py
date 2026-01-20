
import pdfplumber
import re
import json
import os

def parse_by_unit_keyword(text):
    syllabus_content = {}
    units = re.findall(r'Unit\s+(\d+):\s*(.*?)\n(.*?)(?=\nUnit\s+\d+|$)', text, re.DOTALL)
    if not units:
        return None
    for unit_num, unit_title, unit_content in units:
        unit_key = f"Unit {unit_num}"
        topics = [f"{unit_title.strip()}"]
        topics.extend([line.strip() for line in unit_content.split('\n') if line.strip()])
        syllabus_content[unit_key] = topics
    return syllabus_content

def parse_by_chapter_keyword(text):
    syllabus_content = {}
    # Regex to find chapters like "1. Introduction [1 Hour]"
    chapters = re.findall(r'(?:\n|\A)(\d+)\.\s+([A-Z][A-Za-z\s\(\)\-\/]+)\s+\[\d+\s+Hours?\]\n(.*?)(?=\n\d+\.|\Z)', text, re.DOTALL)
    if not chapters:
        return None

    for chap_num, chap_title, chap_content in chapters:
        unit_key = f"Unit {chap_num}"
        topics = [chap_title.strip()]
        # Sub-topics are often numbered like 2.1, 2.2
        sub_topics = re.findall(r'\d+\.\d+\.?\s(.*?)\n', chap_content)
        if sub_topics:
            topics.extend([st.strip() for st in sub_topics])
        else: # if no sub-topics, just split by line
            topics.extend([line.strip() for line in chap_content.split('\n') if line.strip()])
        syllabus_content[unit_key] = topics
    return syllabus_content

def parse_by_headings(text):
    syllabus_content = {}
    # This is a heuristic approach. It looks for capitalized headings that are followed by a colon or are on their own line.
    # It splits the text by what looks like a heading.
    potential_headings = re.findall(r'\n([A-Z][A-Za-z\s,]+(?::)?)\n', text)
    if not potential_headings:
        # Fallback for comma-separated list of topics on one line before details
        potential_headings = re.findall(r'([A-Z][A-Za-z\s,]+)\n', text)
        if not potential_headings or len(potential_headings) < 3: # arbitrary threshold to avoid false positives
             return None

    content_sections = re.split(r'\n(?:[A-Z][A-Za-z\s,]+(?::)?)\n', text)
    if len(content_sections) < len(potential_headings):
         return None # Split didn't work as expected

    content_sections.pop(0) # First element is usually empty or intro

    unit_num = 1
    for i, heading in enumerate(potential_headings):
        heading = heading.strip().replace(':', '')
        if "Reference" in heading:
            continue
        unit_key = f"Unit {unit_num}"
        if i < len(content_sections):
            content = content_sections[i]
            topics = [line.strip() for line in content.split('\n') if line.strip()]
            if topics:
                syllabus_content[unit_key] = [heading] + topics
                unit_num += 1

    return syllabus_content if syllabus_content else None


def clean_text(text):
    """
    Removes common headers, footers, and other boilerplate text.
    """
    lines = text.split('\n')
    # Filter out lines containing common boilerplate
    unwanted_patterns = ['kathmandu university', 'dhulikhel', 'kavre', 'department of', 'subject:', 'course:']
    lines = [line for line in lines if not any(pattern in line.lower() for pattern in unwanted_patterns)]
    # Remove page numbers (simple regex for a number on its own)
    lines = [line for line in lines if not re.match(r'^\s*\d+\s*$', line)]
    return '\n'.join(lines)

def extract_syllabus_data(pdf_path):
    subject_code = os.path.basename(pdf_path).split('_')[0]
    full_text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                full_text += text + "\n"

    cleaned_text = clean_text(full_text)
    # Try parsing strategies on the cleaned text
    syllabus_data = parse_by_unit_keyword(cleaned_text)
    if syllabus_data:
        return {subject_code: syllabus_data}

    syllabus_data = parse_by_chapter_keyword(full_text)
    if syllabus_data:
        return {subject_code: syllabus_data}

    syllabus_data = parse_by_headings(full_text)
    if syllabus_data:
        return {subject_code: syllabus_data}

    return {subject_code: {"Unit 1": ["Could not automatically parse syllabus."]}}


def main():
    pdf_files = [f for f in os.listdir('.') if f.endswith('.pdf')]
    full_syllabus = {}
    for pdf_file in pdf_files:
        print(f"Processing {pdf_file}...")
        data = extract_syllabus_data(pdf_file)
        full_syllabus.update(data)

    with open('syllabus_ground_truth.json', 'w') as f:
        json.dump(full_syllabus, f, indent=2)
    print("Syllabus processing complete. Output written to syllabus_ground_truth.json")

if __name__ == "__main__":
    main()
