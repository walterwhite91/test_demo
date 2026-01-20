
import json
import os
from groq import Groq
import time

def generate_neighboring_questions(question, unit):
    """
    Generates 4 neighboring questions based on the 1-2-1 rule.
    """
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
    prompt = f"""
    Given the following question from {unit}:
    '{question}'

    Generate 4 neighboring questions following the 1-2-1 rule:
    1.  One rephrasing of the original question.
    2.  Two related questions on the same topic within the same unit.
    3.  One question that increases the complexity.

    Return the questions as a valid JSON array of strings, like this:
    ["question 1", "question 2", "question 3", "question 4"]
    """
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        model="llama-3.3-70b-versatile",
    )
    try:
        return json.loads(chat_completion.choices[0].message.content)
    except json.JSONDecodeError:
        print("Failed to decode JSON, attempting to parse manually.")
        content = chat_completion.choices[0].message.content
        # Naive parsing, assuming one question per line
        questions = [line.strip() for line in content.split('\n') if line.strip() and '?' in line]
        return questions

def generate_exam_mode_answer(question):
    """
    Generates an exam mode answer for a given question.
    """
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
    prompt = f"""
    Generate a direct and professional exam mode answer for the following question.
    Use bolding for critical keywords and bullet points for structured steps.

    Question: {question}
    """
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        model="llama-3.3-70b-versatile",
    )
    return chat_completion.choices[0].message.content

def generate_guided_mode_answer(question):
    """
    Generates a Socratic-style guided mode answer for a given question.
    """
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
    prompt = f"""
    Generate a Socratic-style guided mode answer for the following question.
    Do not provide the answer directly. Instead, ask leading questions or give conceptual hints.
    Use phrases like: 'To understand this, let's look at...', 'What do you think happens when...', 'Recall the principle of...'

    Question: {question}
    """
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        model="llama-3.3-70b-versatile",
    )
    return chat_completion.choices[0].message.content

def main():
    with open('refactored_dataset.json', 'r') as f:
        dataset = json.load(f)

    expanded_data = []

    for i, item in enumerate(dataset):
        print(f"Processing item {i+1}/{len(dataset)}: {item['question']}")
        try:
            neighboring_questions = generate_neighboring_questions(item['question'], item['unit'])
            for question in neighboring_questions:
                exam_answer = generate_exam_mode_answer(question)
                guided_answer = generate_guided_mode_answer(question)

                expanded_data.append({
                    "subject": item['subject'],
                    "unit": item['unit'],
                    "question": question,
                    "exam_mode_answer": exam_answer,
                    "guided_mode_answer": guided_answer
                })
                time.sleep(1) # a small delay to avoid rate limiting
        except Exception as e:
            print(f"Error processing item {i+1}: {e}")

    with open('expanded_dataset.json', 'w') as f:
        json.dump(expanded_data, f, indent=2)

if __name__ == "__main__":
    main()
