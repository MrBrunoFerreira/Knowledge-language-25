import re
import lmstudio as lms

def extract_entities_from_question(question: str, graph) -> list[str]:
    """
    Very naive entity matcher: looks for node names that appear in the question (case-insensitive).
    """
    entities = []
    question_lower = question.lower()
    for node in graph.nodes:
        if str(node).lower() in question_lower:
            entities.append(str(node))
    return entities

def find_facts(graph, entities: list[str]) -> list[str]:
    """
    From a list of entities, return readable facts from the graph as strings.
    """
    facts = []
    facts_tuple = []
    for entity in entities:
        for neighbor in graph.successors(entity):
            relation = graph[entity][neighbor].get("label", "related_to")
            facts.append(f"{entity} {relation} {neighbor}.")
            facts_tuple.append((entity, relation, neighbor))
    return facts, facts_tuple

def query_kg(graph, question: str) -> list[str]:
    """
    Given a question, find relevant facts from the knowledge graph.
    """
    entities = extract_entities_from_question(question, graph)
    facts, facts_tuples = find_facts(graph, entities)
    return facts, facts_tuples

def answer_with_kg_context(graph, question: str) -> str:
    """
    Retrieves facts from the KG related to the question and uses them as context for LLM to answer.
    """
    facts, facts_tuples = query_kg(graph, question)

    if not facts:
        return "No relevant facts were found in the knowledge base.", []

    # Format context
    context = "\n".join(f"- {fact}" for fact in facts)

    # Prompt for the LLM
    system_prompt = (
    "You are a helpful and articulate assistant that answers questions based on a symbolic knowledge base.\n"
    "You will receive a list of factual statements, followed by a question.\n"
    "Use the facts to generate a natural, human-like answer that is fluent and coherent.\n"
    "Your response should be informative and well-written, not a mere copy of the facts.\n"
    "If the answer cannot be inferred from the provided facts, say that you don't have enough information.\n"
    )

    user_prompt = f"""Facts:
    {context}

    Question: {question}
    Answer:"""

    model = lms.llm()
    chat = lms.Chat(system_prompt)
    chat.add_user_message(user_prompt)

    stream = model.respond_stream(chat, on_message=chat.append)

    # Capturar a resposta final
    flag = False
    output = ""
    for fragment in stream:
        if flag:
            output += fragment.content
        if fragment.content == "<|channel|>final<|message|>":
            flag = True

    return output.strip(), facts_tuples