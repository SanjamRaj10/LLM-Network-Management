
import ollama

response = ollama.chat(
    model="qwen2.5:3b",
    messages=[
        {
            "role": "user",
            "content": "Explain what packet loss means in computer networks in exactly two sentences."
        }
    ]
)

print("\n========== OLLAMA RESPONSE ==========\n")
print(response["message"]["content"])
