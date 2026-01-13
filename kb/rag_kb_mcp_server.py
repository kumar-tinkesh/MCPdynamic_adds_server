import logging
import json
from typing import List, Optional
import requests
import fitz
import faiss
import numpy as np
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer

# ---------------------------
# CONFIG
# ---------------------------
PDF_URLS = [
    "https://static.realpython.com/python-cheatsheet.pdf"
]
CHUNK_SIZE = 500
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
SERVER_NAME = "pdf_rag_kb"
SERVER_DESCRIPTION = "RAG knowledge base server using PDFs"

# ---------------------------
# LOGGING
# ---------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# ---------------------------
# GLOBALS
# ---------------------------
all_chunks: List[str] = []
index: Optional[faiss.IndexFlatL2] = None
model: Optional[SentenceTransformer] = None

# ---------------------------
# Pydantic Models
# ---------------------------
class MCPRequest(BaseModel):
    query: str
    max_results: int | None = 5

# ---------------------------
# HELPERS
# ---------------------------
def fetch_pdf_text(url: str) -> str:
    logging.info(f"Fetching PDF: {url}")
    r = requests.get(url)
    r.raise_for_status()
    doc = fitz.open(stream=r.content, filetype="pdf")
    text = "\n".join([page.get_text() for page in doc])
    logging.info(f"Extracted text from PDF: {url} ({len(text)} chars)")
    return text

def chunk_text(text: str, chunk_size: int = 500) -> List[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end
    return chunks

def initialize_kb():
    global all_chunks, index, model
    all_chunks = []
    for url in PDF_URLS:
        try:
            text = fetch_pdf_text(url)
            chunks = chunk_text(text, CHUNK_SIZE)
            all_chunks.extend(chunks)
            logging.info(f"Loaded {len(chunks)} chunks from {url}")
        except Exception as e:
            logging.error(f"Failed to load PDF from {url}: {e}")

    logging.info(f"Total chunks loaded: {len(all_chunks)}")

    logging.info("Loading embedding model...")
    model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    logging.info("Computing embeddings...")
    embeddings = model.encode(all_chunks, show_progress_bar=True, convert_to_numpy=True)

    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)
    logging.info(f"FAISS index created with {index.ntotal} vectors.")

def semantic_search(query: str, top_k: int = 5):
    global model, index, all_chunks
    if model is None or index is None:
        raise RuntimeError("Knowledge base not initialized. Please restart the server.")
    q_emb = model.encode([query], convert_to_numpy=True)
    distances, indices = index.search(q_emb, top_k)
    results = [
        {"text": all_chunks[i], "score": float(distances[0][k])}
        for k, i in enumerate(indices[0])
    ]
    logging.info(f"Query: '{query}' | Top {top_k} results returned")
    return results

# ---------------------------
# FASTAPI APP
# ---------------------------
app = FastAPI(title="RAG KB MCP Server In-Memory")

@app.on_event("startup")
async def startup_event():
    """Initialize the knowledge base when the server starts"""
    logging.info("Initializing knowledge base on startup...")
    try:
        initialize_kb()
        logging.info("Knowledge base initialization complete.")
    except Exception as e:
        logging.error(f"Failed to initialize knowledge base: {e}", exc_info=True)
        raise  # Re-raise to prevent server from starting with invalid state

# ---------------------------
# MCP INITIALIZATION (JSON-RPC 2.0)
# ---------------------------
@app.post("/mcp")
async def mcp_endpoint(req: Request):
    """
    MCP Manager JSON-RPC 2.0 endpoint for:
      - initialize
      - tools/list
      - tools/call
    """
    data = await req.json()
    req_id = data.get("id", 1)
    method = data.get("method", "")
    params = data.get("params", {})

    # ----- Initialize -----
    if method == "initialize":
        result = {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {}
            },
            "serverInfo": {
                "name": SERVER_NAME,
                "description": SERVER_DESCRIPTION,
                "version": "1.0.0"
            }
        }
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    # ----- List Tools (MCP protocol: tools/list) -----
    if method == "tools/list":
        result = {
            "tools": [
                {
                    "name": "knowledge_query",
                    "description": "Query PDFs knowledge base using semantic search",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The search query string"
                            },
                            "max_results": {
                                "type": "integer",
                                "description": "Maximum number of results to return",
                                "default": 5
                            }
                        },
                        "required": ["query"]
                    }
                }
            ]
        }
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    # ----- Call Tool (MCP protocol: tools/call) -----
    if method == "tools/call":
        tool_name = params.get("name")
        tool_arguments = params.get("arguments", {})
        
        if tool_name == "knowledge_query":
            query = tool_arguments.get("query")
            top_k = tool_arguments.get("max_results", 5)
            if not query:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32602, "message": "Missing query parameter"}
                }
            try:
                results = semantic_search(query, top_k)
                # Format results as MCP tool call result with content
                result_text = json.dumps(results, indent=2)
                result = {
                    "content": [
                        {
                            "type": "text",
                            "text": result_text
                        }
                    ]
                }
                return {"jsonrpc": "2.0", "id": req_id, "result": result}
            except Exception as e:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32603, "message": f"Tool execution error: {str(e)}"}
                }
        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"}
            }

    # ----- Unknown Method -----
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method '{method}' not found"}
    }

# ---------------------------
# RUN SERVER
# ---------------------------
if __name__ == "__main__":
    import uvicorn
    logging.info("Starting RAG KB MCP server (in-memory) on port 9003")
    uvicorn.run(app, host="0.0.0.0", port=9003, reload=False)
