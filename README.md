# Knowledge-language-25

Repository for the **KnowledgeGPT** demo project of the course _Knowledge and Language_ (2025/2026, FCTUC).  
This project illustrates how to combine **symbolic Knowledge Representation** with **Natural Language Processing** to build a **retrieval-augmented chatbot** using structured facts.


## 💡 What is “KnowledgeGPT”?

**KnowledgeGPT** is a symbolic RAG (Retrieval-Augmented Generation) demo that allows users to:
- Upload documents (e.g., PDFs)
- Extract structured knowledge (triples)
- Build a **Knowledge Graph**
- Interact with the data via:
  - a **LLM-powered chatbot**
  - **SPARQL queries** over RDF data

It showcases a real-world application of combining **NLP pipelines**, **Knowledge Graphs**, and **LLMs** for factual, explainable question answering.


---

## 🎯 Goal

To build a chatbot that can answer questions based on a **symbolic knowledge base (KB)** automatically extracted from text documents.

The KB is constructed via **entity and relation extraction**, stored as a graph (NetworkX + RDF), and used to:
- Retrieve supporting facts to inject into an LLM prompt  
- Enable structured queries (SPARQL) over the data

---

## 🧱 Components

- 📄 **Document Upload**: PDF or TXT via Streamlit UI
- 🔍 **Knowledge Extraction**: subject–predicate–object triples from text using LLMs
- 🌐 **Knowledge Representation**:
  - NetworkX graph for reasoning
  - RDF generation for formal queries
- 🌟 **LLM Integration**:
  - Use extracted facts as prompt context
  - Provide answers with justifications
- 🧪 **Evaluation Tools**:
  - Manual scoring of triples
  - Evaluation of answer correctness
- 🔎 **SPARQL Interface**:
  - Explore RDF graph via custom SPARQL queries
  - Retrieve data with human-readable labels

---

## 🚀 How it works

1. **Upload** a PDF or text file  
2. **Extract** triples using a local or remote LLM (via LM Studio or OpenAI API)  
3. **Build** the Knowledge Graph and visualize it interactively  
4. **Ask** questions via a chatbot interface, which uses relevant facts from the KG  
5. **Query** the RDF graph directly using SPARQL  
6. **Evaluate** the extracted knowledge and chatbot answers manually


---

## ⚙️ Installation

Clone the repo and install dependencies:
```bash
pip install -r requirements.txt
```

---

## ▶️ Run the App

```bash
python streamlit run app.py
```

---

## 🧪 Environment Notes

This demo was developed and tested on:

- macOS (Unix-based system)
- Python 3.12
- LM Studio (for local LLM inference)
- Streamlit 1.35+

While it should also work on Linux or Windows, minor adjustments may be needed (e.g., file paths, PDF rendering, terminal encoding).

If you're using **Windows**, make sure:
- You have a working Python environment
- You install the necessary C++ build tools if compilation errors appear
- You adapt paths in the code if errors related to `data/` or encoding arise