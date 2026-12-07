# Cognia AI
### Local LLM-Based Conversational AI Chatbot

Cognia AI is a locally hosted conversational chatbot built using Python, LangChain, LangGraph, Ollama, and Streamlit.

It uses the Qwen 2.5 0.5B Instruct language model through Ollama to generate responses locally. The application combines conversation memory with a keyword-based knowledge retrieval system to provide answers to technical and general questions.

The project is designed to run locally without requiring paid LLM APIs.

## Features

- **Local AI Model:** Uses Qwen 2.5 0.5B Instruct through Ollama.
- **Conversational Interface:** Interactive chatbot built with Streamlit.
- **Conversation Memory:** Maintains conversation context using LangGraph.
- **Personal Fact Memory:** Recognizes and recalls explicitly shared personal preferences.
- **Knowledge Retrieval:** Retrieves relevant information from locally stored JSON knowledge bases using keyword matching.
- **Technical Assistance:** Supports questions about Python, SQL, object-oriented programming, LangChain, LangGraph, and other technical topics.
- **Code Generation:** Generates programming examples and includes Python syntax validation.
- **Recipe Knowledge:** Provides recipes available in its local knowledge base.
- **Local Execution:** Does not depend on paid cloud-based LLM APIs.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | LLM integration and prompt management |
| LangGraph | Chatbot workflow and conversation state |
| Ollama | Local language model execution |
| Qwen 2.5 0.5B | Language model |
| Streamlit | User interface |
| JSON | Local knowledge storage |

## Project Structure

```text
Cognia-AI/
│
├── src/
│   └── chatbot/
│       ├── __init__.py
│       ├── config.py
│       ├── llm.py
│       ├── prompts.py
│       ├── memory.py
│       ├── chain.py
│       ├── code_validator.py
│       │
│       └── knowledge/
│           ├── knowledge_base.json
│           ├── general_knowledge.json
│           └── retriever.py
│
├── web_app.py
├── app.py
├── test_retrieval.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Gayatri0222/Cognia-AI.git
cd Cognia-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create your local `.env` file from the example:

```powershell
Copy-Item .env.example .env
```

The default configuration uses:

```env
OLLAMA_MODEL=qwen2.5:0.5b-instruct
OLLAMA_BASE_URL=http://localhost:11434
```

### 5. Install Ollama

Download and install Ollama from:

https://ollama.com/

### 6. Download the language model

```bash
ollama pull qwen2.5:0.5b-instruct
```

Make sure Ollama is running before starting the application.

### 7. Run Cognia AI

```bash
streamlit run web_app.py
```

The application will open in your browser, usually at:

`http://localhost:8501`

## Running Cognia AI Again

Whenever you close VS Code or stop the application, follow these steps to start Cognia AI again:

1. Open the Cognia-AI project folder in VS Code.
2. Open a new terminal.
3. Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

4. Make sure Ollama is running.
5. Start the application:

```powershell
streamlit run web_app.py
```

6. Open the local URL displayed in the terminal.

**Note:** You do not need to reinstall dependencies or download the language model every time. Your virtual environment and downloaded model remain available on your computer.

## How It Works

1. The user submits a question through the Streamlit interface.
2. LangGraph manages the chatbot workflow and conversation state.
3. The application checks conversation memory and retrieves relevant knowledge from local JSON files.
4. Relevant stored information is used when available.
5. For other questions, the application sends the prompt to the local Qwen model through LangChain and Ollama.
6. The generated response is displayed in the Streamlit interface.

## Knowledge Retrieval

Cognia uses a keyword-based retrieval mechanism to identify relevant information from its local JSON knowledge base.

The retrieved information can provide stored technical explanations, examples, and recipes.

This implementation does not currently use vector embeddings or a vector database.

## Current Limitations

- Response quality depends on the capabilities of the small Qwen 2.5 0.5B model.
- General knowledge responses may require independent verification.
- Knowledge retrieval depends on the topics and keywords stored in the local JSON files.
- Python code validation checks syntax but does not guarantee logical correctness.
- Conversation memory is maintained in memory and does not persist after the application restarts.

## Future Improvements

- Improve knowledge retrieval and query matching.
- Expand technical knowledge.
- Improve programming code validation.
- Optimize response time and generation quality.
- Introduce persistent conversation storage.

## Project Objective

The objective of Cognia AI is to explore the development of a locally hosted conversational AI application using open-source tools and lightweight language models.

The project demonstrates practical implementation of LLM integration, prompt engineering, workflow orchestration, conversation memory, knowledge retrieval, and chatbot interface development.

---

**Developed as an AI Developer project.**
