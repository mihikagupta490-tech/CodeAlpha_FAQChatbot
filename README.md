# FAQ Chatbot

**CodeAlpha Internship — Task 2: Chatbot for FAQs**

A polished, local college information assistant that uses NLTK preprocessing, TF-IDF vectorization, and cosine similarity to match natural-language questions to a structured FAQ dataset.

## Overview

The chatbot answers questions about admissions, examinations, attendance, fees, campus life, placement, certificates, and more. It is not based on keyword-only matching and does not require a paid AI API.

## Features

- Natural-language FAQ matching with TF-IDF and cosine similarity
- 40 realistic sample questions across 40 college-related topics
- Dynamic FAQ categories and clickable browse panel
- Confidence-threshold fallback for unknown questions
- Responsive dark SaaS interface
- Typing indicator, timestamps, clear chat, and new chat controls
- JSON APIs for chat, FAQs, categories, and health
- Automated Flask and NLP tests

## Technology

- Python 3 and Flask
- NLTK for preprocessing
- Scikit-learn for TF-IDF and cosine similarity
- NumPy
- HTML5, CSS3, JavaScript Fetch API
- Pytest

## NLP Workflow

1. Lowercase and remove punctuation/special characters.
2. Tokenize the question.
3. Remove English stopwords.
4. Apply WordNet lemmatization.
5. Combine the main question and alternative phrasings.
6. Fit a unigram/bigram TF-IDF vectorizer.
7. Vectorize the user question using the same fitted vocabulary.
8. Calculate cosine similarity and select the highest-scoring FAQ.
9. Use the configurable threshold to reject low-confidence matches.

## Architecture

```text
app.py                 Flask application and API routes
config.py              Environment-aware configuration
chatbot/nlp_engine.py  Independent NLP and FAQ matching engine
data/faqs.json         Editable FAQ dataset
templates/index.html   Chat interface
static/css/style.css   Responsive visual design
static/js/script.js    Frontend behavior and API integration
tests/test_chatbot.py  Pytest coverage
```

## Setup

### Requirements

- Windows 11/10
- Python 3.10 or newer
- VS Code or PowerShell

### Reuse the existing environment

This project already includes `.venv`. Preserve and activate it:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks the activation script, use the interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Do not create a second `venv` directory for this project.

### Configure NLTK resources

The application downloads required resources at startup when needed:

```powershell
.\.venv\Scripts\python.exe -c "import nltk; nltk.download('stopwords'); nltk.download('wordnet'); nltk.download('omw-1.4'); nltk.download('punkt'); nltk.download('punkt_tab')"
```

## Run

```powershell
.\.venv\Scripts\Activate.ps1
python app.py
```

Open http://127.0.0.1:5000

## Example Questions

- How can I check my attendance?
- How much attendance do I need?
- How does the examination process work?
- Are internships available?
- How can I apply for a scholarship?
- What sports facilities are available?

## API Documentation

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Render the chatbot page |
| POST | `/api/chat` | Match a question and return an answer |
| GET | `/api/faqs` | Return all FAQ records |
| GET | `/api/categories` | Return unique categories |
| GET | `/api/health` | Return application health and counts |

Chat request:

```json
{"question":"How can I check my attendance?"}
```

## Editing the FAQ Dataset

Add or modify entries in `data/faqs.json`. No NLP engine code changes are required. Each entry should include:

- `id`
- `question`
- `alternatives`
- `category`
- `answer`

Restart the Flask server after editing the dataset so TF-IDF vectors are rebuilt.

> **Sample data notice:** The included answers are generic examples, not official policies of a real institution. Confirm fees, eligibility, dates, attendance rules, and procedures with the college.

## Tests

```powershell
pytest -v
```

## GitHub Commands

```powershell
git init
git add .
git commit -m "Add complete CodeAlpha FAQ chatbot"
git branch -M main
git remote add origin https://github.com/<username>/CodeAlpha_FAQChatbot.git
git push -u origin main
```

Do not push to GitHub without your explicit permission.

## Future Improvements

- Multilingual support
- Chat history persistence
- FAQ feedback and answer ratings
- Advanced semantic embedding models
- Admin dashboard for FAQ management
- Institutional authentication and role management

## Author

**Project:** CodeAlpha FAQ Chatbot

**Internship:** CodeAlpha

**Task:** Task 2 — Chatbot for FAQs

## Screenshots

Add screenshots or a short demo recording here before submission.
