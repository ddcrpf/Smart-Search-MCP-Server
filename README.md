# Smart Search MCP Server

A Model Context Protocol (MCP) server that provides intelligent file-search functionality with both exact keyword matching and semantic similarity suggestions when no exact match is found.

## Features

- **Exact Keyword Matching**: Searches for exact keyword matches in files
- **Position Tracking**: Returns line numbers and character positions for all matches
- **Match Counting**: Provides total count of keyword occurrences
- **Semantic Search**: When no exact matches are found, uses Embedding Model to suggest top 5 semantically similar words
- **Case-Insensitive Search**: Flexible matching regardless of case

## Installation

1. Clone this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Starting the Server

```bash
python server.py
```

### Tool: smart_search

**Parameters:**
- `file_path` (string, required): Path to the file to search
- `keyword` (string, required): Keyword to search for

**Behavior:**

1. **Exact Match Found**: Returns all matches with:
   - Line numbers
   - Character positions
   - Line content
   - Total count

2. **No Exact Match**: Returns top 5 semantically similar words with:
   - Similar words found in the file
   - Similarity scores (0-1)
   - Line numbers and content

## Example: 
### Start MCP Inspector 
run the below cmd to start the MCP inspector. This will open in a browser. 
```bash
npx @modelcontextprotocol/inspector python3 server.py
```
### Demo Screenshots

![Select the Tool "smart_search"](assets/mcp_inspector_selecttool.png)
*Selecting the smart_search MCP tool in Inspector*

![Provide a file path, and search for any keyword](assets/word_match_found.png)
*Exact match found example*

![if the keyword is not found, it will return closest matches](assets/match_not_found_1.png)
*Semantic fallback: no match - similar words returned*

![searching for ironman in beauty and beast returns nothing.](assets/match_not_found_2.png)
*Searching for ironman in beauty and beast returns nothing. *

<hr>


### 👤 Author
Pranjal Chaubey
