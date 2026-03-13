# 🔍 Resume Job Matcher — Semantic Search AI

> A production-style AI application built for the **Endee.io internship evaluation**.  
> Upload your resume → Get jobs ranked by semantic vector similarity → Apply instantly.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-2.x-black)
![Claude AI](https://img.shields.io/badge/Claude-AI%20Powered-purple)
![Vector Search](https://img.shields.io/badge/Vector-Semantic%20Search-green)

---

## 📌 Problem Statement

Job seekers upload their resume to dozens of job portals but still apply to wrong roles — wasting time on jobs they're underqualified or overqualified for.

**This app solves that** by using semantic vector similarity to compare a candidate's resume against a database of 48 job listings across 41 companies — and only showing jobs with **80%+ compatibility**.

---

## 🎯 Project Overview

A full-stack Flask web application that:
1. Accepts resume upload (PDF / DOCX / TXT) or pasted text
2. Extracts and processes resume content
3. Runs **semantic vector similarity search** against 48 job listings
4. Filters and returns only **80%+ match jobs**
5. Uses **Claude AI** to analyze the resume and give career advice

---

## 🏗️ System Design

```
User Uploads Resume
        ↓
  Text Extraction
  (PDF / DOCX / TXT)
        ↓
  TF-IDF Vectorization
  (Resume + All 48 Jobs)
        ↓
  Cosine Similarity Score
  (Resume Vector vs Job Vectors)
        ↓
  Skill Overlap Score
  (Matched skills / Total skills)
        ↓
  Weighted Blend
  (60% skill overlap + 40% TF-IDF)
        ↓
  Filter: Score ≥ 80%
        ↓
  Claude AI Analysis
  (Skills, Gaps, Action Items)
        ↓
  Ranked Results Displayed
```

---

## ⚡ How Endee Vector DB is Used

This project is built around the **core concept of Endee** — vector similarity search.

| Layer | This Project | Production with Endee |
|-------|-------------|----------------------|
| **Vectorization** | TF-IDF vectors | Dense embeddings (sentence-transformers) stored in Endee DB |
| **Similarity Search** | Cosine similarity (sklearn) | Endee's ultra-fast ANN vector search |
| **Scale** | 48 jobs in memory | Billions of embeddings with millisecond latency |
| **Query** | Resume text → vector → compare | Resume embedding → Endee query → top-k results |

**To integrate Endee in production:**
```python
from endee import EndeeClient

client = EndeeClient(api_key="your_key")

# Store job embeddings
client.upsert("jobs", [
    {"id": job["id"], "vector": embed(job["description"]), "metadata": job}
    for job in JOBS
])

# Query with resume
results = client.query("jobs", vector=embed(resume_text), top_k=10, threshold=0.8)
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Flask |
| Semantic Search | TF-IDF + Cosine Similarity (scikit-learn) |
| AI Analysis | Anthropic Claude API |
| PDF Parsing | pdfplumber |
| DOCX Parsing | docx2txt |
| Frontend | HTML, CSS, JavaScript (vanilla) |
| Deployment | Render / localhost |

---

## 📁 Project Structure

```
resume-job-matcher/
│
├── app.py                  # Flask backend + semantic search logic
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
│
└── templates/
    └── index.html          # Custom frontend UI
```

---

## ⚙️ Setup & Run Instructions

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/resume-job-matcher.git
cd resume-job-matcher
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set your Anthropic API key
```bash
# Windows
set ANTHROPIC_API_KEY=your_api_key_here

# Mac / Linux
export ANTHROPIC_API_KEY=your_api_key_here
```
> Get your free API key at: https://console.anthropic.com

### 4. Run the app
```bash
python app.py
```

### 5. Open in browser
```
http://localhost:5000
```

---

## 🚀 Features

- 📄 **Resume Upload** — PDF, DOCX, or plain text supported
- 🔍 **Semantic Vector Search** — TF-IDF cosine similarity matching
- 🎯 **80% Filter** — Only shows strong matches, no irrelevant jobs
- 🤖 **Claude AI Analysis** — Detects skills, finds gaps, gives action items
- 🏢 **48 Jobs / 41 Companies** — Covers AI, backend, frontend, DevOps, security and more
- ⚡ **Instant Results** — Fast vector computation with ranked results
- 🔗 **Direct Apply Links** — One click to apply at each company

---

## 📊 Scoring Algorithm

```python
# Skill overlap score (60% weight)
matched = count(job_skills that appear in resume)
skill_score = matched / total_job_skills

# TF-IDF semantic score (40% weight)
tfidf_norm = min(cosine_similarity * 4, 1.0)

# Final blended score
final_score = (0.6 * skill_score) + (0.4 * tfidf_norm) * 100

# Only show jobs with score >= 80%
```

---

## 🏢 Companies in Database

`Google` `Amazon` `Microsoft` `Meta AI` `Flipkart` `Razorpay` `Swiggy` `Zomato`  
`PhonePe` `CRED` `Zepto` `Groww` `Meesho` `Ola` `Hotstar` `Paytm`  
`Sarvam AI` `Endee.io` `Adobe` `Uber` `LinkedIn` `Figma` `Polygon`  
`CoinDCX` `Zscaler` `HackerOne` `Qualcomm` `Oracle` `Wipro` `TCS` `Infosys`  
`Myntra` `Atlassian` `Walmart` `Nutanix` `Niramai` `Samsung R&D` + more

---

## 🔮 Future Improvements

- [ ] Replace TF-IDF with Endee vector DB for production-scale semantic search
- [ ] Add sentence-transformers for dense embeddings
- [ ] Scrape real-time job listings from LinkedIn / Naukri
- [ ] Add user authentication and saved searches
- [ ] Deploy on cloud with Endee as the vector backend

---

## 👤 Author

Built for **Endee.io Internship Evaluation — 2027 Batch**  
Galgotias University | B.Tech CSE

---

## ⭐ Acknowledgements

- [Endee Vector DB](https://github.com/endee-io/endee) — Inspiration for the vector search architecture
- [Anthropic Claude](https://anthropic.com) — AI-powered resume analysis
