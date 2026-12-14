import os
import urllib.request
import json

def get_repo_context(max_chars=12000):
    """Collects code files in the repo so the local AI can read your codebase."""
    context = []
    ignore_dirs = {".git", "node_modules", "__pycache__", "venv", ".venv"}
    allowed_exts = {".py", ".js", ".ts", ".html", ".css", ".md", ".json", ".yml"}
    
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        for file in files:
            if any(file.endswith(ext) for ext in allowed_exts):
                path = os.path.join(root, file)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        context.append(f"--- FILE: {path} ---\n{f.read()}\n")
                except Exception:
                    pass
    return "\n".join(context)[:max_chars]

def ask_local_ai(question):
    url = "http://localhost:11434/api/chat"
    repo_code = get_repo_context()
    
    payload = {
        "model": "qwen2.5-coder:3b",
        "stream": False,
        "messages": [
            {
                "role": "system",
                "content": f"You are an expert AI coding assistant embedded in this repository. Write clean, working code and explain changes concisely based on the codebase below:\n\n{repo_code}"
            },
            {"role": "user", "content": question}
        ]
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as response:
        result = json.loads(response.read().decode("utf-8"))
        return result["message"]["content"]

if __name__ == "__main__":
    prompt = os.environ.get("AI_PROMPT") or input("Ask your local repo AI: ")
    print(ask_local_ai(prompt))
