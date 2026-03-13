from flask import Flask, request, jsonify, render_template
import pdfplumber
import docx2txt
import anthropic
import json
import io
import os
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

JOBS = [
    # ── AI / ML ──────────────────────────────────────────────────────────────
    {"id": 1, "title": "AI/ML Engineer", "company": "Google DeepMind", "location": "Bangalore",
     "salary": "₹25–45 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Python", "TensorFlow", "PyTorch", "Machine Learning", "Deep Learning", "NLP"],
     "description": "Build large-scale ML models for Google products. Research and production AI systems.",
     "apply_url": "https://careers.google.com"},
    {"id": 2, "title": "Machine Learning Engineer", "company": "Meta AI", "location": "Bangalore",
     "salary": "₹30–55 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Python", "PyTorch", "Machine Learning", "Deep Learning", "Distributed Training", "CUDA"],
     "description": "Build ML infrastructure and models powering Facebook, Instagram and WhatsApp.",
     "apply_url": "https://metacareers.com"},
    {"id": 3, "title": "Applied Scientist", "company": "Adobe", "location": "Noida",
     "salary": "₹22–38 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Python", "Machine Learning", "Computer Vision", "Deep Learning", "Research", "PyTorch"],
     "description": "Research and deploy ML models for Adobe Creative Cloud products.",
     "apply_url": "https://adobe.com/careers"},
    {"id": 4, "title": "AI Research Engineer", "company": "Microsoft Research", "location": "Bangalore",
     "salary": "₹28–50 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Python", "Machine Learning", "NLP", "Deep Learning", "Research", "TensorFlow", "PyTorch"],
     "description": "Conduct AI research and build next-generation intelligent systems at Microsoft.",
     "apply_url": "https://careers.microsoft.com"},
    {"id": 5, "title": "NLP / Generative AI Engineer", "company": "Sarvam AI", "location": "Bangalore",
     "salary": "₹20–40 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["LLMs", "Transformers", "Python", "RAG", "Vector Databases", "HuggingFace", "Fine-tuning"],
     "description": "Build AI models for Indian languages. LLM-based products and speech systems.",
     "apply_url": "https://sarvam.ai/careers"},
    {"id": 6, "title": "GenAI Engineer", "company": "Infosys", "location": "Bangalore",
     "salary": "₹12–22 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Python", "LLMs", "RAG", "LangChain", "Vector Databases", "Prompt Engineering", "Azure OpenAI"],
     "description": "Build enterprise generative AI solutions and LLM-powered applications for clients.",
     "apply_url": "https://infosys.com/careers"},
    {"id": 7, "title": "Data Scientist", "company": "Flipkart", "location": "Bangalore",
     "salary": "₹18–30 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Python", "SQL", "Machine Learning", "Statistics", "Pandas", "Scikit-learn", "Data Analysis"],
     "description": "Drive data-driven decisions for India's largest e-commerce platform.",
     "apply_url": "https://jobs.flipkart.com"},
    {"id": 8, "title": "Data Scientist", "company": "Swiggy", "location": "Bangalore",
     "salary": "₹16–28 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Python", "SQL", "Machine Learning", "Statistics", "A/B Testing", "Pandas", "Spark"],
     "description": "Build recommendation, pricing and demand forecasting models for food delivery.",
     "apply_url": "https://swiggy.com/careers"},
    {"id": 9, "title": "ML Platform Engineer", "company": "Uber", "location": "Bangalore",
     "salary": "₹25–45 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Python", "Machine Learning", "MLOps", "Kubernetes", "Spark", "Kafka", "Feature Engineering"],
     "description": "Build and maintain Uber's ML platform used by hundreds of data scientists globally.",
     "apply_url": "https://uber.com/careers"},
    {"id": 10, "title": "SDE Intern (AI/ML)", "company": "Endee.io", "location": "Bangalore",
     "salary": "₹20,000–25,000/mo", "type": "Internship", "remote": "Onsite",
     "skills": ["Python", "Vector Databases", "Semantic Search", "RAG", "Machine Learning", "GitHub"],
     "description": "Build production AI apps using Endee vector database. Semantic search and RAG pipelines.",
     "apply_url": "https://endee.io"},

    # ── Software Development ──────────────────────────────────────────────────
    {"id": 11, "title": "Software Development Engineer", "company": "Amazon", "location": "Hyderabad",
     "salary": "₹20–35 LPA", "type": "Full-Time", "remote": "Onsite",
     "skills": ["Java", "Python", "AWS", "Distributed Systems", "Data Structures", "Algorithms", "System Design"],
     "description": "Design and build scalable distributed systems. Contribute to AWS infrastructure.",
     "apply_url": "https://amazon.jobs"},
    {"id": 12, "title": "Software Engineer", "company": "Google", "location": "Bangalore",
     "salary": "₹25–50 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["C++", "Python", "Java", "Data Structures", "Algorithms", "System Design", "Distributed Systems"],
     "description": "Build products used by billions. Work on Search, Maps, YouTube or Cloud infrastructure.",
     "apply_url": "https://careers.google.com"},
    {"id": 13, "title": "Software Engineer II", "company": "Microsoft", "location": "Hyderabad",
     "salary": "₹22–40 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["C#", "Python", "Java", "Azure", "Data Structures", "Algorithms", "REST APIs"],
     "description": "Build enterprise software and cloud services used worldwide.",
     "apply_url": "https://careers.microsoft.com"},
    {"id": 14, "title": "SDE-2", "company": "Myntra", "location": "Bangalore",
     "salary": "₹18–30 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Java", "Spring Boot", "Microservices", "MySQL", "Redis", "Kafka", "REST APIs"],
     "description": "Build fashion e-commerce platform features for 50M+ users.",
     "apply_url": "https://myntra.com/careers"},
    {"id": 15, "title": "Backend Engineer", "company": "Zepto", "location": "Mumbai",
     "salary": "₹14–24 LPA", "type": "Full-Time", "remote": "Onsite",
     "skills": ["Go", "Python", "PostgreSQL", "Redis", "Kafka", "Microservices", "System Design"],
     "description": "Build high-performance backend systems for India's fastest grocery delivery startup.",
     "apply_url": "https://zepto.com/careers"},
    {"id": 16, "title": "Backend Developer", "company": "PhonePe", "location": "Bangalore",
     "salary": "₹18–32 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Java", "Spring Boot", "MySQL", "Redis", "Kafka", "Microservices", "AWS"],
     "description": "Build payment infrastructure handling 300M+ transactions for India's top UPI app.",
     "apply_url": "https://phonepe.com/careers"},
    {"id": 17, "title": "Full Stack Developer", "company": "Razorpay", "location": "Bangalore",
     "salary": "₹15–28 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["React", "Node.js", "JavaScript", "TypeScript", "MongoDB", "REST APIs", "PostgreSQL"],
     "description": "Build fintech products used by millions of businesses across India.",
     "apply_url": "https://razorpay.com/jobs"},
    {"id": 18, "title": "Full Stack Engineer", "company": "Groww", "location": "Bangalore",
     "salary": "₹15–26 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["React", "Node.js", "JavaScript", "TypeScript", "PostgreSQL", "Redis", "AWS"],
     "description": "Build investment and trading products for India's fastest growing fintech.",
     "apply_url": "https://groww.in/careers"},
    {"id": 19, "title": "Software Engineer Intern", "company": "Atlassian", "location": "Bangalore",
     "salary": "₹60,000–80,000/mo", "type": "Internship", "remote": "Hybrid",
     "skills": ["Java", "Python", "JavaScript", "Data Structures", "Algorithms", "REST APIs", "Git"],
     "description": "Work on Jira, Confluence or Trello. Build tools used by 10M+ developers worldwide.",
     "apply_url": "https://atlassian.com/company/careers"},
    {"id": 20, "title": "Engineering Intern", "company": "Walmart Global Tech", "location": "Bangalore",
     "salary": "₹50,000–70,000/mo", "type": "Internship", "remote": "Hybrid",
     "skills": ["Java", "Python", "SQL", "Data Structures", "Algorithms", "Spring Boot", "Git"],
     "description": "Work on retail technology powering Walmart's global supply chain and e-commerce.",
     "apply_url": "https://careers.walmart.com"},

    # ── Frontend / Mobile ─────────────────────────────────────────────────────
    {"id": 21, "title": "Frontend Engineer", "company": "Zomato", "location": "Gurgaon",
     "salary": "₹14–24 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["React", "JavaScript", "TypeScript", "CSS", "HTML", "Redux", "Performance Optimization"],
     "description": "Build beautiful, fast web experiences for India's top food delivery platform.",
     "apply_url": "https://zomato.com/careers"},
    {"id": 22, "title": "React Native Developer", "company": "Meesho", "location": "Bangalore",
     "salary": "₹12–22 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["React Native", "JavaScript", "TypeScript", "Redux", "REST APIs", "Mobile Development"],
     "description": "Build mobile apps for 150M+ users on India's social commerce platform.",
     "apply_url": "https://meesho.com/careers"},
    {"id": 23, "title": "Android Developer", "company": "CRED", "location": "Bangalore",
     "salary": "₹16–26 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Android", "Kotlin", "Java", "Jetpack Compose", "MVVM", "Firebase", "REST APIs"],
     "description": "Build polished Android experiences for India's premium fintech app.",
     "apply_url": "https://cred.club/careers"},
    {"id": 24, "title": "iOS Developer", "company": "Paytm", "location": "Noida",
     "salary": "₹14–24 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Swift", "iOS", "Xcode", "UIKit", "SwiftUI", "REST APIs", "Core Data"],
     "description": "Build iOS apps for India's leading payments and financial services platform.",
     "apply_url": "https://paytm.com/careers"},

    # ── DevOps / Cloud / SRE ─────────────────────────────────────────────────
    {"id": 25, "title": "DevOps / Cloud Engineer", "company": "Microsoft Azure", "location": "Hyderabad",
     "salary": "₹18–32 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Kubernetes", "Docker", "CI/CD", "Terraform", "Azure", "Linux", "Python", "Ansible"],
     "description": "Manage cloud infrastructure and deployment pipelines for Azure services globally.",
     "apply_url": "https://careers.microsoft.com"},
    {"id": 26, "title": "Site Reliability Engineer", "company": "LinkedIn", "location": "Bangalore",
     "salary": "₹22–40 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Kubernetes", "Docker", "Python", "Go", "Linux", "Prometheus", "Grafana", "CI/CD"],
     "description": "Ensure reliability and performance of LinkedIn's platform used by 900M+ members.",
     "apply_url": "https://linkedin.com/jobs"},
    {"id": 27, "title": "Cloud Infrastructure Engineer", "company": "Nutanix", "location": "Bangalore",
     "salary": "₹18–32 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["AWS", "Python", "Terraform", "Kubernetes", "Linux", "Networking", "Automation"],
     "description": "Build hyper-converged infrastructure software used in enterprise data centers globally.",
     "apply_url": "https://nutanix.com/careers"},

    # ── Data Engineering ──────────────────────────────────────────────────────
    {"id": 28, "title": "Data Engineer", "company": "Ola", "location": "Bangalore",
     "salary": "₹14–24 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Python", "SQL", "Spark", "Kafka", "Airflow", "Data Pipelines", "Hadoop", "Hive"],
     "description": "Build data pipelines and infrastructure for real-time analytics at Ola.",
     "apply_url": "https://ola.com/careers"},
    {"id": 29, "title": "Data Engineer", "company": "Hotstar", "location": "Bangalore",
     "salary": "₹16–26 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Python", "SQL", "Spark", "Kafka", "AWS", "Data Pipelines", "Airflow"],
     "description": "Build data infrastructure powering streaming analytics for 300M+ viewers.",
     "apply_url": "https://hotstar.com/careers"},

    # ── Computer Vision ───────────────────────────────────────────────────────
    {"id": 30, "title": "Computer Vision Engineer", "company": "Ola Electric", "location": "Bangalore",
     "salary": "₹18–30 LPA", "type": "Full-Time", "remote": "Onsite",
     "skills": ["Python", "OpenCV", "Deep Learning", "YOLO", "PyTorch", "C++", "Image Processing"],
     "description": "Develop vision systems for autonomous vehicle features and quality inspection.",
     "apply_url": "https://olaelectric.com/careers"},
    {"id": 31, "title": "Computer Vision Engineer", "company": "Niramai", "location": "Bangalore",
     "salary": "₹12–22 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Python", "OpenCV", "Deep Learning", "TensorFlow", "Medical Imaging", "Image Processing"],
     "description": "Build AI-powered breast cancer screening using thermal imaging.",
     "apply_url": "https://niramai.com/careers"},

    # ── Cybersecurity ─────────────────────────────────────────────────────────
    {"id": 32, "title": "Cybersecurity Engineer", "company": "Zscaler", "location": "Pune",
     "salary": "₹18–35 LPA", "type": "Full-Time", "remote": "Remote",
     "skills": ["Network Security", "Python", "Penetration Testing", "Cloud Security", "Linux", "SIEM"],
     "description": "Secure cloud infrastructure for global enterprises with zero-trust architecture.",
     "apply_url": "https://zscaler.com/careers"},
    {"id": 33, "title": "Security Engineer", "company": "Razorpay", "location": "Bangalore",
     "salary": "₹15–28 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Python", "Network Security", "VAPT", "Cloud Security", "Linux", "Cryptography", "OWASP"],
     "description": "Secure fintech infrastructure processing billions in payments.",
     "apply_url": "https://razorpay.com/jobs"},
    {"id": 34, "title": "Ethical Hacker / Pentester", "company": "HackerOne", "location": "Remote",
     "salary": "₹12–22 LPA", "type": "Full-Time", "remote": "Remote",
     "skills": ["Penetration Testing", "Python", "Burp Suite", "Linux", "Network Security", "OWASP", "CTF"],
     "description": "Find and report vulnerabilities in client systems through bug bounty programs.",
     "apply_url": "https://hackerone.com/careers"},

    # ── Blockchain ────────────────────────────────────────────────────────────
    {"id": 35, "title": "Blockchain Developer", "company": "CoinDCX", "location": "Mumbai",
     "salary": "₹15–28 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Solidity", "Web3.js", "Ethereum", "Smart Contracts", "JavaScript", "DeFi", "Hardhat"],
     "description": "Build decentralized applications and smart contracts for India's leading crypto exchange.",
     "apply_url": "https://coindcx.com/careers"},
    {"id": 36, "title": "Web3 Developer", "company": "Polygon", "location": "Remote",
     "salary": "₹18–35 LPA", "type": "Full-Time", "remote": "Remote",
     "skills": ["Solidity", "Ethereum", "Web3.js", "Smart Contracts", "TypeScript", "DeFi", "Layer 2"],
     "description": "Build the future of Web3 on Polygon's Layer 2 blockchain network.",
     "apply_url": "https://polygon.technology/careers"},

    # ── Product / UI ──────────────────────────────────────────────────────────
    {"id": 37, "title": "UI/UX Engineer", "company": "Figma", "location": "Bangalore",
     "salary": "₹20–35 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["React", "TypeScript", "CSS", "Figma", "Design Systems", "HTML", "Animation"],
     "description": "Build Figma's design tool UI used by 10M+ designers worldwide.",
     "apply_url": "https://figma.com/careers"},
    {"id": 38, "title": "Frontend Intern", "company": "Razorpay", "location": "Bangalore",
     "salary": "₹30,000–50,000/mo", "type": "Internship", "remote": "Hybrid",
     "skills": ["React", "JavaScript", "HTML", "CSS", "TypeScript", "Git", "REST APIs"],
     "description": "Work on Razorpay's dashboard and developer tools used by thousands of businesses.",
     "apply_url": "https://razorpay.com/jobs"},

    # ── QA / Testing ─────────────────────────────────────────────────────────
    {"id": 39, "title": "QA / SDET Engineer", "company": "Wipro", "location": "Pune",
     "salary": "₹8–16 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["Selenium", "Python", "Java", "Test Automation", "JIRA", "API Testing", "CI/CD"],
     "description": "Build and maintain automated test suites for enterprise software products.",
     "apply_url": "https://wipro.com/careers"},

    # ── Database / Embedded ───────────────────────────────────────────────────
    {"id": 40, "title": "Database Engineer", "company": "Oracle", "location": "Hyderabad",
     "salary": "₹14–25 LPA", "type": "Full-Time", "remote": "Hybrid",
     "skills": ["SQL", "Oracle DB", "PL/SQL", "Python", "Performance Tuning", "Data Modeling", "Linux"],
     "description": "Work on Oracle's database engine used by Fortune 500 companies globally.",
     "apply_url": "https://oracle.com/careers"},
    {"id": 41, "title": "Embedded Systems Engineer", "company": "Qualcomm", "location": "Hyderabad",
     "salary": "₹15–28 LPA", "type": "Full-Time", "remote": "Onsite",
     "skills": ["C", "C++", "Embedded Systems", "RTOS", "Linux", "ARM", "Hardware Debugging"],
     "description": "Build firmware and drivers for Qualcomm's Snapdragon chip platforms.",
     "apply_url": "https://qualcomm.com/careers"},

    # ── Internships ───────────────────────────────────────────────────────────
    {"id": 42, "title": "Software Engineer Intern", "company": "Google", "location": "Bangalore",
     "salary": "₹80,000–100,000/mo", "type": "Internship", "remote": "Hybrid",
     "skills": ["Python", "Java", "C++", "Data Structures", "Algorithms", "System Design", "Git"],
     "description": "Work on real Google products. Mentored by senior engineers over 12 weeks.",
     "apply_url": "https://careers.google.com/students"},
    {"id": 43, "title": "Data Science Intern", "company": "Amazon", "location": "Hyderabad",
     "salary": "₹60,000–80,000/mo", "type": "Internship", "remote": "Hybrid",
     "skills": ["Python", "SQL", "Machine Learning", "Statistics", "Pandas", "Scikit-learn", "Data Analysis"],
     "description": "Work on real ML and analytics problems across Amazon's businesses.",
     "apply_url": "https://amazon.jobs/students"},
    {"id": 44, "title": "ML Research Intern", "company": "Samsung R&D", "location": "Bangalore",
     "salary": "₹40,000–60,000/mo", "type": "Internship", "remote": "Hybrid",
     "skills": ["Python", "Deep Learning", "PyTorch", "TensorFlow", "Computer Vision", "NLP", "Research"],
     "description": "Research and prototype next-gen AI features for Samsung mobile devices.",
     "apply_url": "https://samsung.com/careers"},
    {"id": 45, "title": "Backend Intern", "company": "Swiggy", "location": "Bangalore",
     "salary": "₹35,000–50,000/mo", "type": "Internship", "remote": "Hybrid",
     "skills": ["Java", "Python", "SQL", "REST APIs", "Microservices", "Git", "Data Structures"],
     "description": "Build backend services powering food discovery, ordering and delivery.",
     "apply_url": "https://swiggy.com/careers"},
    {"id": 46, "title": "DevOps Intern", "company": "Infosys", "location": "Pune",
     "salary": "₹25,000–35,000/mo", "type": "Internship", "remote": "Hybrid",
     "skills": ["Linux", "Docker", "Git", "Python", "CI/CD", "Bash", "Jenkins"],
     "description": "Learn and work on enterprise DevOps pipelines and cloud deployments.",
     "apply_url": "https://infosys.com/careers"},
    {"id": 47, "title": "Cybersecurity Intern", "company": "TCS", "location": "Chennai",
     "salary": "₹20,000–30,000/mo", "type": "Internship", "remote": "Hybrid",
     "skills": ["Network Security", "Python", "Linux", "OWASP", "Ethical Hacking", "Wireshark"],
     "description": "Work on security assessments and vulnerability management for enterprise clients.",
     "apply_url": "https://tcs.com/careers"},
    {"id": 48, "title": "Android Intern", "company": "Flipkart", "location": "Bangalore",
     "salary": "₹30,000–50,000/mo", "type": "Internship", "remote": "Hybrid",
     "skills": ["Android", "Kotlin", "Java", "XML", "REST APIs", "Git", "MVVM"],
     "description": "Build Android features for Flipkart's app used by 100M+ shoppers.",
     "apply_url": "https://jobs.flipkart.com"},
]


def extract_text(file) -> str:
    filename = file.filename.lower()
    content = file.read()
    if filename.endswith(".pdf"):
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            return "\n".join(p.extract_text() or "" for p in pdf.pages)
    elif filename.endswith(".docx"):
        return docx2txt.process(io.BytesIO(content))
    else:
        return content.decode("utf-8", errors="ignore")


def rank_jobs(resume_text: str):
    resume_tokens = set(resume_text.lower().split())
    job_docs = [f"{j['title']} {' '.join(j['skills'])} {j['description']}" for j in JOBS]
    corpus = [resume_text] + job_docs
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    tfidf = vectorizer.fit_transform(corpus)
    raw_scores = cosine_similarity(tfidf[0:1], tfidf[1:]).flatten()

    results = []
    for job, raw in zip(JOBS, raw_scores.tolist()):
        job_skills = [s.lower() for s in job["skills"]]
        matched = sum(1 for s in job_skills if any(w in resume_tokens for w in s.split()))
        skill_score = matched / len(job_skills) if job_skills else 0
        tfidf_norm = min(raw * 4, 1.0)
        blended = (0.6 * skill_score) + (0.4 * tfidf_norm)
        final_score = round(blended * 100, 1)
        results.append({
            "job": job,
            "score": final_score,
            "matched_skills": matched,
            "total_skills": len(job_skills)
        })

    results.sort(key=lambda x: x["score"], reverse=True)
    strong_matches = [r for r in results if r["score"] >= 80]

    if not strong_matches:
        return {"jobs": results[:5], "filtered": False, "threshold": 80}
    return {"jobs": strong_matches, "filtered": True, "threshold": 80}


def analyze_with_claude(resume_text: str, top_jobs: list) -> dict:
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        return {"error": "No API key set"}
    client = anthropic.Anthropic(api_key=api_key)
    job_summary = "\n".join(
        f"- {r['job']['title']} at {r['job']['company']} (match: {r['score']}%)"
        for r in top_jobs[:5]
    )
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        system="""You are a professional career advisor. Analyze resumes and give actionable advice.
Respond ONLY with a valid JSON object with these exact keys:
- skills_found: array of skill strings detected
- strengths: string (2-3 sentences)
- gaps: string (2-3 sentences about skill gaps)
- top_recommendation: string (best job pick and why)
- action_items: array of exactly 3 short action strings""",
        messages=[{
            "role": "user",
            "content": f"Resume:\n{resume_text[:3000]}\n\nTop matched jobs:\n{job_summary}\n\nAnalyze and respond in JSON only."
        }]
    )
    raw = message.content[0].text
    try:
        return json.loads(raw.replace("```json", "").replace("```", "").strip())
    except Exception:
        return {"skills_found": [], "strengths": raw, "gaps": "", "top_recommendation": "", "action_items": []}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    resume_text = ""
    if "file" in request.files and request.files["file"].filename:
        resume_text = extract_text(request.files["file"])
    elif request.form.get("text"):
        resume_text = request.form.get("text")

    if not resume_text.strip():
        return jsonify({"error": "No resume content provided"}), 400

    rank_result = rank_jobs(resume_text)
    analysis = analyze_with_claude(resume_text, rank_result["jobs"])

    return jsonify({
        "jobs": rank_result["jobs"],
        "filtered": rank_result["filtered"],
        "threshold": rank_result["threshold"],
        "analysis": analysis
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
