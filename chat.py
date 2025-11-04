from flask import Flask, request, render_template_string
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import HuggingFacePipeline
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
from pinecone import Pinecone
import sys
from pathlib import Path
import logging

# Add config directory to path
sys.path.append(str(Path(__file__).parent))
from config.config import (
    PINECONE_API_KEY,
    PINECONE_INDEX_NAME,
    PINECONE_NAMESPACE,
    HF_EMBEDDING_MODEL,
    HF_LLM_MODEL,
    SECRET_KEY,
    DEBUG_MODE,
    API_HOST,
    API_PORT
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY

# ====== Setup Pinecone ======
if not PINECONE_API_KEY:
    logger.error("PINECONE_API_KEY not configured. Please set it in .env file.")
    raise ValueError("PINECONE_API_KEY is required for the chatbot to function")

pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(PINECONE_INDEX_NAME)

# ====== Embedding Model ======
embedding = HuggingFaceEmbeddings(model_name=HF_EMBEDDING_MODEL)

# ====== Load smaller LLM (for CPU) ======
tokenizer = AutoTokenizer.from_pretrained(HF_LLM_MODEL)
model = AutoModelForSeq2SeqLM.from_pretrained(HF_LLM_MODEL)

pipe = pipeline(
    "text2text-generation",
    model=model,
    tokenizer=tokenizer,
    max_new_tokens=512,
    temperature=0.3,
)
llm = HuggingFacePipeline(pipeline=pipe)

# ====== Chat function ======
def chat_with_pinecone(query: str) -> str:
    """
    Query the RAG system using Pinecone vector database and LLM.
    """
    try:
        # Embed user query
        query_vector = embedding.embed_query(query)

        # Query Pinecone index for top 3 relevant chunks
        response = index.query(
            vector=query_vector,
            top_k=3,
            namespace=PINECONE_NAMESPACE,
            include_metadata=True
        )

        # Extract texts from retrieved metadata
        retrieved_texts = [match['metadata']['text'] for match in response['matches']]

        # Combine context
        context = "\n\n".join(retrieved_texts)

        # Prepare prompt for LLM
        prompt = f"Context:\n{context}\n\nQuestion: {query}\nAnswer:"

        # Generate answer
        answer = llm(prompt)
        return answer
    except Exception as e:
        logger.error(f"Error in chat_with_pinecone: {e}")
        return f"I apologize, but I encountered an error processing your question: {str(e)}"

# ====== Simple HTML UI ======
html_template = """
<!DOCTYPE html>
<html>
<head>
    <title>Cyber Security Chatbot</title>
    <style>
        body { font-family: Arial; background: #f9f9f9; padding: 20px; max-width: 600px; margin: auto; }
        h2 { text-align: center; }
        form { display: flex; gap: 10px; margin-top: 20px; }
        input[type=text] { flex-grow: 1; padding: 10px; font-size: 16px; border-radius: 6px; border: 1px solid #ccc; }
        input[type=submit] { padding: 10px 20px; font-size: 16px; background: #1976d2; color: white; border: none; border-radius: 6px; cursor: pointer; }
        .answer { margin-top: 30px; background: #fff3e0; padding: 15px; border-radius: 8px; border: 1px solid #ffcc80; white-space: pre-wrap; }
    </style>
</head>
<body>
    <h2>Cyber Security Chatbot</h2>
    <form method="POST" action="/">
        <input type="text" name="query" placeholder="Ask your question..." required autofocus />
        <input type="submit" value="Ask" />
    </form>
    {% if answer %}
        <div class="answer">{{ answer }}</div>
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    answer = None
    if request.method == "POST":
        query = request.form.get("query")
        if query:
            answer = chat_with_pinecone(query)
    return render_template_string(html_template, answer=answer)

if __name__ == "__main__":
    logger.info(f"Starting Cybersecurity Chatbot on {API_HOST}:{API_PORT + 1}")
    app.run(host=API_HOST, port=API_PORT + 1, debug=DEBUG_MODE)
