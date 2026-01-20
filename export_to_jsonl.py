
import json
import os

def escape_latex(text):
    """
    Escapes backslashes in LaTeX expressions for JSON compatibility.
    """
    return text.replace('\\', '\\\\')

def main():
    # Load the refactored and expanded datasets
    with open('refactored_dataset.json', 'r') as f:
        refactored_data = json.load(f)

    with open('expanded_dataset.json', 'r') as f:
        expanded_data = json.load(f)

    # Combine the datasets
    full_dataset = refactored_data + expanded_data

    output_filepath = 'intelligence/data/processed/gemma_ku_train_v1.jsonl'

    # Ensure the output directory exists
    os.makedirs(os.path.dirname(output_filepath), exist_ok=True)

    with open(output_filepath, 'w') as f_out:
        for item in full_dataset:
            subject_code = item.get('subject', 'UNKNOWN')
            unit = item.get('unit', 'UNKNOWN')
            question = item.get('question', '')

            # Process Exam Mode
            exam_output = item.get('exam_mode_answer', '')
            if exam_output:
                exam_entry = {
                    "instruction": f"Subject: {subject_code} | Mode: Exam | Unit: {unit}",
                    "input": question,
                    "output": escape_latex(exam_output)
                }
                f_out.write(json.dumps(exam_entry) + '\n')

            # Process Guided Mode
            guided_output = item.get('guided_mode_answer', '')
            if guided_output:
                guided_entry = {
                    "instruction": f"Subject: {subject_code} | Mode: Guided | Unit: {unit}",
                    "input": question,
                    "output": escape_latex(guided_output)
                }
                f_out.write(json.dumps(guided_entry) + '\\n')

    print(f"Successfully exported data to {output_filepath}")

if __name__ == "__main__":
    main()
