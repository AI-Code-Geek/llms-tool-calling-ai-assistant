# AI Documentation Assistant

A Streamlit-based chatbot that uses Ollama LLM with tool calling to help you interact with your documentation files using natural language.

## Features

- **Natural Language Queries**: Ask questions about your documentation in plain English
- **Tool Calling**: LLM automatically decides when to read files, list files, or search for content
- **Configurable Directory**: Set any directory path for your documentation files
- **Multiple Tools**:
  - `read_file`: Read complete content of a markdown file
  - `list_all_files`: List all available markdown files
  - `search_files`: Search for files by keyword in names or content
- **Chat Interface**: User-friendly Streamlit chat UI with conversation history
- **Model Selection**: Choose from different Ollama models

## Use Case

Build an AI assistant that:
- Understands your questions in natural language
- Automatically finds and reads relevant documentation
- Provides accurate answers from your local files
- Saves time and improves productivity

## Prerequisites

- Python 3.8+
- Ollama installed and running ([Install Ollama](https://ollama.ai))
- At least one Ollama model pulled (e.g., `llama3.2`)

## Installation

### Step 1: Clone or Download Repository

Clone or download this repository to your local machine.

### Step 2: Set Up Virtual Environment

It's recommended to use a virtual environment to isolate project dependencies.

**For Windows:**
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate
```

**For macOS/Linux:**
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

### Step 3: Install Python Dependencies

With the virtual environment activated, install the required packages:

```bash
pip install -r requirements.txt
```

The `requirements.txt` includes:
- `streamlit` - Web framework for the chat interface
- `ollama` - Python client for Ollama LLM

### Step 4: Install and Start Ollama

Download and install Ollama from [https://ollama.ai](https://ollama.ai)

Then pull a model:
```bash
ollama pull llama3.2
```

### Step 5: Create Your Documentation Directory

```bash
mkdir docs
# Add your markdown files to this directory
```

## Usage

1. **Activate the virtual environment** (if not already activated):

   **For Windows:**
   ```bash
   venv\Scripts\activate
   ```

   **For macOS/Linux:**
   ```bash
   source venv/bin/activate
   ```

2. **Start the application**:
   ```bash
   streamlit run app.py
   ```

3. **Configure in the sidebar**:
   - Set the documentation directory path (default: `./docs`)
   - Select your preferred Ollama model
   - Verify the directory is found and files are detected

4. **Ask questions**:
   - "What's in the API guide?"
   - "List all available documentation"
   - "Search for files about authentication"
   - "Read the installation guide"

## How It Works

### The Flow

```
User Question → Streamlit UI → Ollama LLM (with tool definitions)
                                      ↓
                            Decides which tool to call
                                      ↓
                            Executes Python function
                                      ↓
                            Returns result to LLM
                                      ↓
                            Generates natural answer
                                      ↓
                            Display to user
```

### Tool Calling Process

1. **User asks a question**: "What's in the installation guide?"
2. **LLM analyzes** the question and available tools
3. **LLM decides** to call `read_file("installation.md")`
4. **Python function** reads the file from disk
5. **LLM receives** the file content
6. **LLM generates** a natural language answer
7. **User sees** the response in the chat

## Project Structure

```
llms-tool-calling-ai-assistant/
│
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── .gitignore            # Git ignore rules
│
└── docs/                 # Your documentation directory (create this)
    ├── api-guide.md
    ├── installation.md
    └── ... (your markdown files)
```

## Configuration

### Documentation Directory

In the sidebar, you can configure:
- **Documentation Directory**: Path to your markdown files (can be absolute or relative)
  - Example: `./docs`
  - Example: `C:/Users/YourName/Documents/my-docs`
  - Example: `/home/user/documentation`

The app will:
- Validate the directory exists
- Count available markdown files
- Show status in the sidebar

### Model Selection

Choose from available Ollama models:
- `llama3.2` (recommended)
- `llama3.1`
- `llama2`
- `mistral`
- `mixtral`

Make sure to pull the model first:
```bash
ollama pull llama3.2
```

## Available Tools

### 1. read_file
**Purpose**: Read the complete content of a markdown file

**Example**: "Read the API guide"

**What happens**:
- LLM calls: `read_file("api-guide.md")`
- Returns: Full file content
- LLM summarizes or answers based on content

### 2. list_all_files
**Purpose**: List all available markdown files in the directory

**Example**: "What documentation is available?"

**What happens**:
- LLM calls: `list_all_files()`
- Returns: List of all .md files with sizes
- LLM presents the list to the user

### 3. search_files
**Purpose**: Search for files containing specific keywords

**Example**: "Find files about authentication"

**What happens**:
- LLM calls: `search_files("authentication")`
- Searches: File names and content
- Returns: Matching files
- LLM presents results

## Example Interactions

### Example 1: Reading a File
```
User: "What's in the installation guide?"

LLM: *calls read_file("installation.md")*