import streamlit as st
import ollama
from pathlib import Path
from typing import Dict, List, Any

# Tool definitions
tools = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the complete content of a markdown file from the configured documentation directory",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_name": {
                        "type": "string",
                        "description": "Name of the markdown file (e.g., 'api-guide.md')"
                    }
                },
                "required": ["file_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_all_files",
            "description": "List all available markdown files in the configured documentation directory",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_files",
            "description": "Search for markdown files containing specific keywords in their names or content",
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "Keyword to search for in file names or content"
                    }
                },
                "required": ["keyword"]
            }
        }
    }
]

# Tool implementation functions
def read_file(file_name: str, docs_dir: Path) -> str:
    """Read and return markdown file content"""
    file_path = docs_dir / file_name

    if not file_path.exists():
        return f"❌ File not found: {file_name}\n\nAvailable files: {', '.join([f.name for f in docs_dir.glob('**/*.md')])}"

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return f"📄 Content of {file_name}:\n\n{content}"
    except Exception as e:
        return f"❌ Error reading file {file_name}: {str(e)}"

def list_all_files(docs_dir: Path) -> str:
    """List all markdown files in directory"""
    if not docs_dir.exists():
        return f"❌ Documentation directory not found: {docs_dir}"

    md_files = list(docs_dir.glob('**/*.md'))

    if not md_files:
        return f"📭 No markdown files found in {docs_dir}"

    result = f"📚 Found {len(md_files)} markdown file(s) in {docs_dir}:\n\n"
    for file in sorted(md_files):
        relative_path = file.relative_to(docs_dir)
        file_size = file.stat().st_size
        result += f"  • {relative_path} ({file_size} bytes)\n"

    return result

def search_files(keyword: str, docs_dir: Path) -> str:
    """Search for files containing keyword"""
    if not docs_dir.exists():
        return f"❌ Documentation directory not found: {docs_dir}"

    md_files = list(docs_dir.glob('**/*.md'))
    matching_files = []

    for file in md_files:
        # Check filename
        if keyword.lower() in file.name.lower():
            matching_files.append((file, "filename"))
            continue

        # Check content
        try:
            with open(file, 'r', encoding='utf-8') as f:
                content = f.read()
                if keyword.lower() in content.lower():
                    matching_files.append((file, "content"))
        except Exception:
            continue

    if not matching_files:
        return f"🔍 No files found containing '{keyword}'"

    result = f"🔍 Found {len(matching_files)} file(s) containing '{keyword}':\n\n"
    for file, match_type in matching_files:
        relative_path = file.relative_to(docs_dir)
        result += f"  • {relative_path} (matched in {match_type})\n"

    return result

# Available functions mapping
def get_available_functions(docs_dir: Path) -> Dict[str, Any]:
    """Return mapping of function names to implementations"""
    return {
        'read_file': lambda **kwargs: read_file(**kwargs, docs_dir=docs_dir),
        'list_all_files': lambda **kwargs: list_all_files(docs_dir=docs_dir),
        'search_files': lambda **kwargs: search_files(**kwargs, docs_dir=docs_dir)
    }

def run_tool_calls(messages: List[Dict], available_functions: Dict[str, Any], model: str) -> str:
    """Execute tool calls and get final response from LLM"""
    # Get initial response from LLM
    response = ollama.chat(
        model=model,
        messages=messages,
        tools=tools
    )

    # Check if LLM wants to call tools
    if response['message'].get('tool_calls'):
        # Add assistant's response with tool calls to messages
        messages.append(response['message'])

        # Execute each tool call
        for tool in response['message']['tool_calls']:
            function_name = tool['function']['name']
            arguments = tool['function']['arguments']

            # Call the actual function
            if function_name in available_functions:
                function_to_call = available_functions[function_name]
                function_result = function_to_call(**arguments)

                # Add tool result to conversation
                messages.append({
                    'role': 'tool',
                    'content': function_result
                })

        # Get final response from LLM with tool results
        final_response = ollama.chat(
            model=model,
            messages=messages
        )

        return final_response['message']['content']
    else:
        # No tool calls needed, return direct response
        return response['message']['content']

# Streamlit UI
def main():
    st.set_page_config(
        page_title="AI Documentation Assistant",
        page_icon="💬",
        layout="wide"
    )

    st.title("💬 AI Documentation Assistant")
    st.markdown("Ask questions about your documentation files using natural language!")

    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")

        # Documentation directory input
        docs_directory = st.text_input(
            "Documentation Directory",
            value="./docs",
            help="Path to the directory containing your markdown files"
        )

        # Model selection
        model = st.selectbox(
            "Ollama Model",
            options=["llama3.2", "llama3.1", "llama2", "mistral", "mixtral"],
            index=0,
            help="Select the Ollama model to use"
        )

        # Verify directory exists
        docs_path = Path(docs_directory)
        if docs_path.exists():
            st.success(f"✅ Directory found: {docs_path.absolute()}")
            md_count = len(list(docs_path.glob('**/*.md')))
            st.info(f"📚 {md_count} markdown files available")
        else:
            st.error(f"❌ Directory not found: {docs_path.absolute()}")
            st.info("Create the directory or update the path above")

        st.markdown("---")
        st.markdown("### 🔧 Available Tools")
        st.markdown("- **read_file**: Read file content")
        st.markdown("- **list_all_files**: List all markdown files")
        st.markdown("- **search_files**: Search by keyword")

        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.rerun()

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask about your documentation..."):
        # Check if directory exists
        docs_path = Path(docs_directory)
        if not docs_path.exists():
            st.error(f"❌ Please configure a valid documentation directory in the sidebar")
            return

        # Add user message to chat
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get available functions with configured directory
        available_functions = get_available_functions(docs_path)

        # Prepare messages for LLM
        messages = [{"role": msg["role"], "content": msg["content"]}
                   for msg in st.session_state.messages]

        # Get response from LLM with tool calling
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response_content = run_tool_calls(messages, available_functions, model)
                    st.markdown(response_content)

                    # Add assistant response to chat history
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response_content
                    })
                except Exception as e:
                    error_msg = f"❌ Error: {str(e)}\n\nMake sure Ollama is running and the model '{model}' is installed."
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg
                    })

if __name__ == "__main__":
    main()