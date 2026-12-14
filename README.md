# Smart Search MCP Server

A [Model Context Protocol](https://modelcontextprotocol.io/) server with one tool, `smart_search`. It searches a text file for a keyword and returns every exact match with its line number and position. If the keyword doesn't appear at all, it falls back to semantic search and suggests the words in the file that are closest in meaning.

## How it works

1. **Exact match.** The search is case-insensitive and looks for the keyword as a substring. Each match comes back with its line number, character position and line content, along with the total count. Up to 20 matches are shown.
2. **Semantic fallback.** If there are no exact matches, the file is split into words and each word is embedded with the `all-MiniLM-L6-v2` sentence-transformer model. The words are ranked by cosine similarity to the keyword, and the top 5 distinct words are returned with their similarity scores, line numbers and line content.

The server talks over stdio, so any MCP client (such as Claude Desktop or the MCP Inspector) can launch it.

## Installation

```bash
git clone https://github.com/ddcrpf/Smart-Search-MCP-Server.git
cd Smart-Search-MCP-Server
pip install -r requirements.txt
```

The embedding model is downloaded from Hugging Face the first time the semantic fallback runs.

## Usage

### Tool: `smart_search`

| Parameter | Type | Description |
|---|---|---|
| `file_path` | string | Path to the text file to search |
| `keyword` | string | Keyword to search for |

`Beauty-and-the-Beast.txt` and `test.txt` are included as sample files.

### MCP Inspector

```bash
npx @modelcontextprotocol/inspector python3 server.py
```

### Claude Desktop

Add the server to your Claude Desktop config. `mcp-config.json` in this repo has the same shape; replace the path with the absolute path to `server.py`:

```json
{
  "mcpServers": {
    "smart-search": {
      "command": "python3",
      "args": ["/absolute/path/to/Smart-Search-MCP-Server/server.py"]
    }
  }
}
```

## Demo

![Selecting the smart_search tool in MCP Inspector](assets/mcp_inspector_selecttool.png)
*Selecting the `smart_search` tool in MCP Inspector*

![Exact match found](assets/word_match_found.png)
*Exact matches, with line numbers, positions and a total count*

![Semantic fallback](assets/match_not_found_1.png)
*No exact match, so semantically similar words are returned*

![No results](assets/match_not_found_2.png)
*Searching for "ironman" in Beauty and the Beast*

## Stack

Python, MCP Python SDK, sentence-transformers (`all-MiniLM-L6-v2`), PyTorch.

## Author

Pranjal Chaubey
