import streamlit as st
import os
import fitz  # PyMuPDF
from extract_knowledge import extract_triples
from knowledge_graph import build_graph
from visualize_kb import render_graph
import streamlit.components.v1 as components
from query_and_answer import answer_with_kg_context
import pandas as pd
from entity_linking import link_entities_to_wikidata
from rdf_generator import build_rdf_graph

# === Page configuration ===
st.set_page_config(page_title="KnowledgeGPT – KG RAG", layout="centered")
st.title("🧠 Your Own Chatbot with Symbolic Knowledge")

# Sidebar mode switch
st.sidebar.title("Interaction Mode")
mode = st.sidebar.radio("Choose how to interact with the Knowledge Base:", ["LLM Chat", "SPARQL"])

st.markdown("Upload documents (.txt or .pdf), extract factual triples, and interact with a Knowledge Graph.")

# === Upload directory ===
UPLOAD_FOLDER = "data"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# === Streamlit session state ===
if "triples" not in st.session_state:
    st.session_state.triples = []

if "linked_entities" not in st.session_state:
    st.session_state.linked_entities = {}

if "graph" not in st.session_state:
    st.session_state.graph = None

if "rdf_graph" not in st.session_state:
    st.session_state.rdf_graph = None

if "text" not in st.session_state:
    st.session_state.text = ""

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []  # list of (user_message, response, facts)

# === File Upload ===
uploaded_file = st.file_uploader("Upload a document", type=["txt", "pdf"])

if uploaded_file:
    file_path = os.path.join(UPLOAD_FOLDER, uploaded_file.name)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    st.success(f"Uploaded: {uploaded_file.name}")

    # === Read file content ===
    if uploaded_file.type == "text/plain":
        with open(file_path, "r", encoding="utf-8") as f:
            st.session_state.text = f.read()

    elif uploaded_file.type == "application/pdf":
        with fitz.open(file_path) as doc:
            text = ""
            for page in doc:
                text += page.get_text()
            st.session_state.text = text

# === Show loaded text ===
if st.session_state.text:
    st.subheader("📄 Document Content")
    st.text_area("Text content", value=st.session_state.text, height=200)

    # === Botão para extrair tripletos ===
    if st.button("🔍 Extract Triples"):
        with st.spinner("Extracting triples..."):
            st.session_state.triples = extract_triples(st.session_state.text)
            st.session_state.graph = build_graph(st.session_state.triples)
            render_graph(st.session_state.graph, output_file="graph.html")

            # Entity linking
            st.session_state.linked_entities = link_entities_to_wikidata(st.session_state.triples)
            # print("✅ Entities linked to Wikidata or local URIs.")
            # print(st.session_state.linked_entities)

            st.session_state.rdf_graph = build_rdf_graph(st.session_state.triples, st.session_state.linked_entities)
            
            # Save RDF Graph to turtle file
            st.session_state.rdf_graph.serialize("kb.ttl", format="turtle")

            # print("✅ RDF saved as kb.ttl")


# === Show extracted triples ===
if st.session_state.triples:
    st.subheader("📚 Extracted Triples")
    for subj, rel, obj in st.session_state.triples:
        st.markdown(f"- **{subj}** -  _{rel}_ - **{obj}**")


# === Show knowledge graph ===
if st.session_state.graph:

    # LLM Chat Mode
    if mode == "LLM Chat":

        st.subheader("🌐 Knowledge Graph")
        with open("graph.html", "r", encoding="utf-8") as f:
            html = f.read()
            components.html(html, height=650, scrolling=True)

        # === Chatbot interface ===
        st.subheader("🗨️ Chat History")

        for entry in st.session_state.chat_history:
            with st.chat_message("user"):
                st.markdown(f"**You:** {entry['user']}")

            with st.chat_message("assistant"):
                st.markdown(f"**KnowledgeGPT:** {entry['bot']}")

                if entry["facts"]:
                    with st.expander("📌 Supporting Facts"):
                        for fact in entry["facts"]:
                            st.markdown(f"- {fact}")
                
                # === Answer evaluation ===
                with st.expander("🧪 Evaluate this answer"):
                    correct = st.radio("Is the answer correct?", ["Yes", "No"], horizontal=True, key=f"eval_correct_{entry['user']}")
                    relevant = st.radio("Is it based on the facts?", ["Yes", "No"], horizontal=True, key=f"eval_relevant_{entry['user']}")
                    clarity = st.slider("Clarity (1–5)", 1, 5, 3, key=f"eval_clarity_{entry['user']}")

                    if st.button("✅ Submit Evaluation", key=f"submit_eval_{entry['user']}"):
                        evaluation = {
                            "type": "answer",
                            "question": entry["user"],
                            "response": entry["bot"],
                            "facts_used": entry["facts"],
                            "correct": correct,
                            "relevant": relevant,
                            "clarity": clarity,
                        }

                        if "evaluations" not in st.session_state:
                            st.session_state.evaluations = []

                        st.session_state.evaluations.append(evaluation)
                        st.success("✅ Evaluation submitted!")
            

        # === Clear chat history ===
        if len(st.session_state.chat_history) != 0:
            if st.button("🧹 Clear Chat", key="clear_chat"):
                st.session_state.chat_history = []
                st.rerun()

        # === Campo de pergunta ===
        with st.form("chat_form"):
            user_question = st.text_input("Type your question:", key="chat_input")
            submitted = st.form_submit_button("💬 Send")

        if submitted and user_question:
            with st.spinner("Consulting the knowledge base..."):
                response, supporting_facts = answer_with_kg_context(st.session_state.graph, user_question)

            st.session_state.chat_history.append(
                {"user": user_question, "bot": response, "facts": supporting_facts}
            )

            # Forçar reload (input desaparece naturalmente)
            st.rerun()
        
        # === Exportar avaliações ===
        if "evaluations" in st.session_state and st.button("📤 Export All Evaluations"):
            df = pd.DataFrame(st.session_state.evaluations)
            df.to_csv("evaluations.csv", index=False)
            st.success("Evaluations exported to evaluations.csv")


    #  SPARQL Query Mode
    elif mode == "SPARQL":
        st.subheader("🕸️ RDF Graph (Turtle format)")

        # from rdf_generator import build_rdf_graph
        # from entity_linking import link_entities_to_wikidata

        # triples = st.session_state.triples  # precisa de estar guardado antes
        # entity_uris = link_entities_to_wikidata(triples)
        # rdf_graph = build_rdf_graph(triples, entity_uris)

        turtle_text = st.session_state.rdf_graph.serialize(format="turtle")

        st.code(turtle_text, language="turtle")

        st.subheader("🔎 SPARQL Query")

        
        # Query 1
        # Example query all triples
        strQuery1 = """SELECT ?s ?p ?o WHERE {
        ?s ?p ?o
        } LIMIT 10
        """
        query1 = st.text_area("SPARQL Query - Example 1:", height=150, value=strQuery1)
        
        if st.button("▶️ Run Query 1", key="run_sparql_1"):
            try:
                results1 = st.session_state.rdf_graph.query(query1)
                st.success(f"{len(results1)} results found.")
                for row in results1:
                    st.markdown(f"- **{row.s}** — *{row.p}* — **{row.o}**")
            except Exception as e:
                st.error(f"Query error: {e}")

        # Query 2
        # Example query all the triples about "Big Bad Wolf"
        strQuery2 = """PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?label ?p ?oLabel
        WHERE {
        ?s rdfs:label ?label .
        FILTER(LCASE(STR(?label)) = "big bad wolf")
        
        ?s ?p ?o .
        # OPTIONAL { ?p rdfs:label ?pLabel . FILTER (lang(?pLabel) = "en") }
        OPTIONAL { ?o rdfs:label ?oLabel . FILTER (lang(?oLabel) = "en") }
        }
        """

        query2 = st.text_area("SPARQL Query - Example 2:", height=150, value=strQuery2)
        if st.button("▶️ Run Query 2", key="run_sparql_2"):
            try:
                results2 = st.session_state.rdf_graph.query(query2)
                st.success(f"{len(results2)} results found.")
                for row in results2:
                    st.markdown(f"- **{row.label}** — *{row.p}* — **{row.oLabel}**")
            except Exception as e:
                st.error(f"Query error: {e}")