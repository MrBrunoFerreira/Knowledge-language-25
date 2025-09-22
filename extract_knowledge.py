# extract_knowledge.py

import lmstudio as lms
import ast

def clean_output(text):
    """
    Removes Markdown-style code blocks from the LLM output.
    """
    if "```" in text:
        lines = text.splitlines()
        # Remove any lines starting/ending with ```
        lines = [line for line in lines if not line.strip().startswith("```")]
        text = "\n".join(lines)
    return text.strip()


def extract_triples(text: str) -> list[tuple]:
    """
    Uses a local LLM via LM Studio to extract factual triples from a given text.
    Returns a list of (subject, predicate, object) tuples.

    LLM Used: openai/gpt-oss-20b
    """

    # Setup model and chat session
    model = lms.llm("openai/gpt-oss-20b")
    chat = lms.Chat("You are an information extraction system. Extract all factual triples (subject, relation, object) from the given text. Respond ONLY with a Python list of tuples.")

    # Add user message with the text to extract from
    chat.add_user_message(f"Text: {text}\n\nTriples:")

    # Get model response (streamed)
    prediction_stream = model.respond_stream(chat, on_message=chat.append)

    # Capture the output after the final message marker
    flagMessage = False
    output = ""

    for fragment in prediction_stream:
        word = fragment.content
        if flagMessage:
            output += word
        if word == "<|channel|>final<|message|>":
            flagMessage = True

    # Try to parse output as Python list of tuples
    try:
        
        cleaned_output = clean_output(output) # Clean the output from code blocks
        triples = ast.literal_eval(cleaned_output) # Safely evaluate string to Python object
        
        # Ensure all elements are strings (Trues and Falses) and tuples of length 3
        normalized_triples = []
        for triple in triples:
            if isinstance(triple, tuple) and len(triple) == 3:
                normalized = tuple(str(part) for part in triple)
                normalized_triples.append(normalized)


        return normalized_triples

    except Exception as e:
        print("Error parsing triples:", e)
        print("Raw output was:", output)
        return []
    
if __name__ == "__main__":
    text = "Bruno Ferreira teaches the course Knowledge and Language at the University of Coimbra."
    triples = extract_triples(text)
    print("Extracted triples:")
    for t in triples:
        print(t)