# Data Pipeline for Gemma Model Fine-Tuning (Offline Version)

This project contains a data pipeline for processing educational materials to create a fine-tuning dataset for a Gemma model. The pipeline includes PDF parsing, semantic unit matching, synthetic data generation, and JSONL export, all designed to run offline with a local LLM.

## How to Generate the Dataset

To generate the full dataset, please follow these steps:

### 1. Install and Run a Local LLM with Ollama

This pipeline uses a local Large Language Model (LLM) through Ollama.

1.  **Install Ollama:** Follow the instructions on the [Ollama website](https://ollama.ai/) to download and install Ollama for your operating system.
2.  **Download a Model:** Once Ollama is running, open your terminal and pull a model. We recommend `gemma:7b` as a starting point.
    ```bash
    ollama pull gemma:7b
    ```
    You can also use other models like `llama3:8b` or `mistral`. Make sure the model is running and accessible before proceeding.

### 2. Install Dependencies

Install the necessary Python libraries using pip:

```bash
pip install pdfplumber ollama
```

### 3. Configure the Model in the Scripts

Before running the pipeline, open `refactor_data.py` and `expand_data.py` and set the `OLLAMA_MODEL` variable at the top of each file to the name of the model you are using (e.g., `'gemma:7b'`).

### 4. Run the Data Pipeline Scripts

The data pipeline is executed by running a series of Python scripts in the following order. Please ensure you run them in this sequence, as each script's output is the next one's input.

1.  **Process PDFs:** This script extracts text from the syllabus PDFs and creates a "ground truth" file that maps subjects to units and topics.
    ```bash
    python process_pdfs.py
    ```
2.  **Refactor Data:** This script matches questions from the `structured_dataset.json` file to the syllabus units using a semantic keyphrase approach with your local LLM. It also generates Socratic-style "Guided Mode" answers.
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

### 5. Locate the Final Dataset

The final, fine-tuning-ready dataset will be located at:

`intelligence/data/processed/gemma_ku_train_v1.jsonl`

You will also find intermediate files (e.g., `refactored_dataset.json`, `expanded_dataset.json`, `excluded_questions.txt`) in the root directory. These can be useful for debugging or for inspecting the pipeline's progress.
