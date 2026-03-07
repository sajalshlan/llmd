# llmd

A FastAPI microservice that converts any webpage into clean Markdown. Designed for feeding web content directly into LLMs without the noise of raw HTML.

---

## Overview

Raw HTML is not suitable for LLM input — it contains navigation bars, footers, ads, and markup that obscure the actual content. `llmd` fetches any URL, extracts the main content using a readability algorithm (the same engine behind Firefox Reader Mode), and returns clean, structured Markdown in a single API call.

---

## How It Works

1. A GET request is made with a URL as the path parameter
2. The page is fetched with a standard browser User-Agent
3. Main content is extracted using `readability-lxml`
4. The HTML is converted to Markdown via `markdownify`
5. The cleaned Markdown is returned as plain text

---

## API

### `GET /{url}`

| Parameter | Description |
|---|---|
| `url` | Any valid URL (plain or URL-encoded). `https://` is prepended automatically if missing. |

**Response:** `text/plain` — the page content as clean Markdown.

**Rate limit:** 10 requests per minute per IP. Returns `429` if exceeded.

### Example

```bash
curl https://your-deployment.com/https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)
```

---

## Features

- Main content extraction using `readability-lxml`
- Clean Markdown output with proper headings, lists, and code blocks
- Rate limiting via `slowapi` (10 requests/minute per IP)
- Automatic URL normalization — handles URL-encoded inputs and missing `https://`

---

## Tech Stack

| | |
|---|---|
| Framework | FastAPI |
| Content extraction | readability-lxml |
| HTML to Markdown | markdownify |
| Rate limiting | slowapi |

---

## Running Locally

### Prerequisites
- Python 3.8+

### Setup

```bash
git clone https://github.com/sajalshlan/llmd.git
cd llmd
pip install -r requirements.txt
```

### Run

```bash
uvicorn s3:app --reload
```

Server starts at `http://localhost:8000`.

### Example Request

```bash
curl http://localhost:8000/https://example.com/some-article
```

---

## Use Cases

- Feeding articles and documentation into LLM prompts
- Building RAG pipelines that ingest live web content
- Cleaning up blog posts or documentation pages for summarization
