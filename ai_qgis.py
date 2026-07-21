import json, urllib.request

def ask_ai(prompt):
    data = json.dumps({"model": "codellama:7b", "prompt": prompt, "stream": False}).encode()
    req = urllib.request.Request("http://localhost:11434/api/generate", data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.loads(response.read())
        print("\n" + "="*50)
        print("AI CODE:")
        print("="*50)
        print(result["response"])
        print("="*50)
        return result["response"]

print("AI loaded! Type: ask_ai('your question')")
