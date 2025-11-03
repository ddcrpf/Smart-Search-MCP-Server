import os
from mcp.server import Server
from mcp.types import Tool, TextContent
from sentence_transformers import SentenceTransformer, util
import torch

app = Server("smart-search-server")

model = None


def load_model():
    global model
    if model is None:
        model = SentenceTransformer('all-MiniLM-L6-v2')
    return model


def find_exact_matches(lines, keyword):
    matches = []
    total_count = 0

    for line_num, line in enumerate(lines, 1):
        line_lower = line.lower()
        keyword_lower = keyword.lower()

        start_pos = 0
        while True:
            pos = line_lower.find(keyword_lower, start_pos)
            if pos == -1:
                break

            matches.append({
                "line_number": line_num,
                "position": pos,
                "line_content": line.strip(),
                "match": line[pos:pos+len(keyword)]
            })
            total_count += 1
            start_pos = pos + 1

    return matches, total_count


def find_similar_words(lines, keyword):
    model = load_model()

    words_with_locations = []
    for line_num, line in enumerate(lines, 1):
        words = line.split()
        for word in words:
            cleaned_word = ''.join(c for c in word if c.isalnum())
            if cleaned_word:
                words_with_locations.append({
                    "word": cleaned_word,
                    "line_number": line_num,
                    "line_content": line.strip()
                })

    if not words_with_locations:
        return []

    keyword_embedding = model.encode(keyword, convert_to_tensor=True)
    word_texts = [item["word"] for item in words_with_locations]
    word_embeddings = model.encode(word_texts, convert_to_tensor=True)

    similarities = util.cos_sim(keyword_embedding, word_embeddings)[0]

    top_indices = torch.topk(similarities, min(5, len(similarities))).indices

    results = []
    seen_words = set()

    for idx in top_indices:
        idx = idx.item()
        word_info = words_with_locations[idx]
        word = word_info["word"]
        similarity = similarities[idx].item()

        if word.lower() != keyword.lower() and word.lower() not in seen_words:
            results.append({
                "word": word,
                "line_number": word_info["line_number"],
                "line_content": word_info["line_content"],
                "similarity_score": round(similarity, 3)
            })
            seen_words.add(word.lower())

            if len(results) == 5:
                break

    return results


@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="smart_search",
            description="Searches for a keyword in a file. Returns exact matches with positions and count. If no exact matches found, returns top 5 semantically similar words.",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file to search in"
                    },
                    "keyword": {
                        "type": "string",
                        "description": "Keyword to search for"
                    }
                },
                "required": ["file_path", "keyword"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name != "smart_search":
        raise ValueError(f"Unknown tool: {name}")

    file_path = arguments.get("file_path")
    keyword = arguments.get("keyword")

    if keyword:
        keyword = keyword.strip()

    if not file_path or not keyword:
        return [TextContent(
            type="text",
            text="Error: Both file_path and keyword are required"
        )]

    if not os.path.exists(file_path):
        return [TextContent(
            type="text",
            text=f"Error: File not found at {file_path}"
        )]

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return [TextContent(
            type="text",
            text=f"Error reading file: {str(e)}"
        )]

    lines = content.splitlines()

    matches, total_count = find_exact_matches(lines, keyword)

    if matches:
        result = f"Found {total_count} exact match(es) for '{keyword}':\n\n"

        display_limit = 20
        matches_to_show = matches[:display_limit]

        for match in matches_to_show:
            result += f"Line {match['line_number']}, Position {match['position']}: {match['line_content']}\n"

        if total_count > display_limit:
            result += f"\n... and {total_count - display_limit} more matches\n"

        result += f"\nTotal count: {total_count}"
    else:
        similar_words = find_similar_words(lines, keyword)

        if similar_words:
            result = f"'{keyword}' not found, but here are similar words:\n\n"
            for idx, item in enumerate(similar_words, 1):
                result += f"{idx}. '{item['word']}' (similarity: {item['similarity_score']})\n"
                result += f"   Line {item['line_number']}: {item['line_content']}\n\n"
        else:
            result = f"No matches or similar words found for '{keyword}'"

    return [TextContent(type="text", text=result)]


if __name__ == "__main__":
    import asyncio
    from mcp.server.stdio import stdio_server

    async def main():
        async with stdio_server() as (read_stream, write_stream):
            await app.run(
                read_stream,
                write_stream,
                app.create_initialization_options()
            )

    asyncio.run(main())
