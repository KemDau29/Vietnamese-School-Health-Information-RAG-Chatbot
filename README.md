# Vietnamese School Health Information RAG Chatbot

## Overview

This project is a medical chatbot that delivers general health information and disease prevention guidance using a Retrieval-Augmented Generation (RAG) approach. The chatbot is built from Vietnamese school health data and relies on textual medical documents collected from public, trusted online sources.

The project includes:
- A Python backend for data loading, text chunking, embedding generation, and retrieval.
- A Node.js / Express web frontend for chat interaction.
- Local data files and a working demo that serves a chatbot UI at `localhost:3000`.

## Repository Structure

- `api.py` - Python API server for chatbot retrieval and answer generation.
- `chatbot.py` - Chatbot interaction logic and prompt handling.
- `chunking.py` - Text splitting and chunk generation for retrieval.
- `clean.py` - Data cleaning utilities.
- `crawl_data.py` - Web crawling and data acquisition scripts.
- `embedding.py` - Embedding creation and management.
- `health_school_raw_data.json` - Raw source data.
- `health_school_cleaned.json` - Cleaned and normalized data.
- `health_school_chunks_final.json` - Final text chunks used for retrieval.
- `index.faiss` - Local FAISS vector index for similarity search.
- `metadata.json` - Metadata for the indexed chunks.
- `school-health-web/` - Frontend application with Express and Handlebars.

## Setup

### Prerequisites

- Python 3.x
- Node.js 18+ or compatible
- npm

### Install Frontend Dependencies

```bash
cd "d:\HCMUTE\IT Project\school-health-web"
npm install
```

### Prepare and Run Backend

From the project root:

```bash
python api.py
```

### Run Frontend Server

From `school-health-web`:

```bash
node server.js
```

## Usage

1. Start the Python backend with `python api.py`.
2. Start the web frontend with `node server.js` from `school-health-web`.
3. Open `http://localhost:3000` in your browser.
4. Ask health-related questions in Vietnamese. The chatbot will retrieve relevant information from the indexed dataset and return a response.

## Notes

- This project is intended for educational and informational purposes only.
- It is not a replacement for professional medical advice.
- The chatbot uses general health information and should not be used for diagnosis.

## Contact

If you need to update the dataset or improve the retrieval pipeline, check the Python scripts in the root folder and the frontend code in `school-health-web/public/js/chat.js`.
