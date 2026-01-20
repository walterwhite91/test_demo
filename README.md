# Data Pipeline for Gemma Model Fine-Tuning

This project contains a data pipeline for processing educational materials to create a fine-tuning dataset for a Gemma model. The pipeline includes PDF parsing, semantic unit matching, synthetic data generation, and JSONL export.

## How to Generate the Dataset

To generate the full dataset, please follow these steps:

### 1. Install Dependencies

Install the necessary Python libraries using pip:

```bash
pip install pdfplumber groq
```

### 2. Set the Groq API Key

You will need a Groq API key to run the data generation scripts. Set it as an environment variable in your terminal:

```bash
export GROQ_API_KEY='YOUR_API_KEY_HERE'
```

### 3. Run the Data Pipeline Scripts

The data pipeline is executed by running a series of Python scripts in the following order. Please ensure you run them in this sequence, as each script's output is the next one's input.

1.  **Process PDFs:** This script extracts text from the syllabus PDFs and creates a "ground truth" file that maps subjects to units and topics.
    ```bash
    python process_pdfs.py
    ```
2.  **Refactor Data:** This script matches questions from the `structured_dataset.json` file to the syllabus units using a semantic keyphrase approach with an LLM. It also generates Socratic-style "Guided Mode" answers.
    ```bash
    python refactor_data.py
    ```
3.  **Expand Data:** This script generates four "Neighboring Questions" for each original question, along with "Exam Mode" and "Guided Mode" answers for each.
    ```bash
    python expand_data.py
    ```
4.  **Export to JSONL:** This script formats the final dataset into the specified JSONL format, with correctly escaped LaTeX.
    ```bash
    python export_to_jsonl.py
    ```

**Note on API Rate Limits:** The `refactor_data.py` and `expand_data.py` scripts make a large number of calls to the Groq API. If you encounter rate-limiting errors, you may need to run these scripts in batches (e.g., by modifying them to process a subset of the data at a time) or wait for your API quota to reset.

### 4. Locate the Final Dataset

The final, fine-tuning-ready dataset will be located at:

`intelligence/data/processed/gemma_ku_train_v1.jsonl`

You will also find intermediate files (e.g., `refactored_dataset.json`, `expanded_dataset.json`, `excluded_questions.txt`) in the root directory. These can be useful for debugging or for inspecting the pipeline's progress.
