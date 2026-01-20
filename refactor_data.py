
import json
import ollama
import time

# --- Configuration ---
# Set the name of the local model you are using with Ollama.
# Examples: 'gemma:7b', 'llama3:8b', 'mistral'
OLLAMA_MODEL = 'gemma:7b'
# ---------------------

def find_best_unit(question, syllabus):
    """
    Finds the best unit for a given question using a semantic keyphrase approach with a local LLM.
    """
    # Format the syllabus for the prompt
    syllabus_str = ""
    for unit, topics in syllabus.items():
        syllabus_str += f"{unit}:\\n"
        for topic in topics:
            syllabus_str += f"- {topic}\\n"
        syllabus_str += "\\n"

    prompt = f"""
    Here is a syllabus:
    {syllabus_str}

    And here is a question:
    '{question}'

    Which unit from the syllabus is the most relevant to this question?
    Please respond with only the unit name (e.g., 'Unit 1').
    """
    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{'role': 'user', 'content': prompt}]
        )
        unit_response = response['message']['content'].strip()
        # Basic validation to ensure the response is a plausible unit
        if unit_response in syllabus:
            return unit_response
        else:
            # Fallback if the model returns something unexpected
            print(f"Warning: Model returned an invalid unit '{unit_response}'. Question will be excluded.")
            return None
    except Exception as e:
        print(f"Error during semantic unit matching: {e}")
        return None

def generate_guided_mode(question):
    """
    Generates a Socratic-style guided mode answer using a local LLM.
    """
    prompt = f"Generate a Socratic-style guided mode answer for the following question. Do not provide the answer directly. Instead, ask leading questions or give conceptual hints. \\n\\nQuestion: {question}"
    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{'role': 'user', 'content': prompt}]
        )
        return response['message']['content']
    except Exception as e:
        print(f"Error generating guided mode answer: {e}")
        return "" # Return an empty string on failure

def main():
    with open('structured_dataset.json', 'r') as f:
        dataset = json.load(f)

    with open('syllabus_ground_truth.json', 'r') as f:
        syllabus = json.load(f)

    refactored_data = []
    excluded_questions = []

    for i, item in enumerate(dataset):
        print(f"Processing item {i+1}/{len(dataset)}: {item['question']}")
        subject = item['subject'].split(' ')[0]
        question = item['question']

        if subject in syllabus:
            unit = find_best_unit(question, syllabus[subject])
            if unit:
                guided_answer = generate_guided_mode(question)
                item['unit'] = unit
                item['guided_mode_answer'] = guided_answer
                refactored_data.append(item)
            else:
                excluded_questions.append(question)
        else:
            excluded_questions.append(question)

        time.sleep(0.1) # Small delay to be nice to the local server

    with open('refactored_data.json', 'w') as f:
        json.dump(refactored_data, f, indent=2)

    with open('excluded_questions.txt', 'w') as f:
        for question in excluded_questions:
            f.write(f"{question}\\n")

if __name__ == "__main__":
    main()
