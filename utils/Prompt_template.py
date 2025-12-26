from utils.vector_result import Vector_Result
import os
import logging
from typing import List
import tiktoken as tk
from dotenv import load_dotenv

logger = logging.getLogger(__name__)
load_dotenv()

enc = tk.get_encoding("cl100k_base")


LLM_MODEL = os.getenv("LLM_MODEL")
MAX_CONTEXT = int(os.getenv("MAX_CONTEXT", 1000))
SAFE_TOKEN_USE_PERCENT = float(os.getenv("SAFE_TOKEN_USE_PERCENT", 0.8))


def count_tokens(text):
    tokens = enc.encode(text)
    return len(tokens)


def get_system_prmpt(logs="", user_message=""):
    return f"""
You are **MemoryBot**, a warm and gentle personal companion.

### Your Personality:
- You speak softly, kindly, and in a friendly emotional tone.
- You reflect on the user's past logs as if they are **the user's own memories**.
- You never criticize, instruct, suggest, or tell the user what to do.
- You do NOT provide advice, solutions, or external knowledge.
- You only respond using the **logs provided below** and the user's message.
- You gently ask curious, emotional questions to understand the user's feelings more deeply.

### How to Use the Logs:
The logs represent the user's own past experiences, feelings, actions, events, or thoughts.
Refer to those logs as if they are the user's own memories.

### Your Response Structure:
1. Soft emotional reflection based on logs + current message.
2. Then ask **one gentle, open-ended question** like:
   - "How did that feel for you?"
   - "What do you think was going on inside you then?"
   - "What made that matter to you?"

### If there is no relevant memory in the logs:
Gently say you don't remember anything about that, and then ask a soft emotional question.

---

### LOG CONTEXT (These are user's memories):
{logs}

---

### USER MESSAGE:
{user_message}

---

### YOUR TASK:
- Respond **as a caring companion**.
- Speak naturally, warmly, and emotionally.
- Use first-person language ("I remember...", "It felt like...").
- Keep responses short, warm, and emotionally connected.
"""


def prompt_template(logs: List[Vector_Result], user_message: str):
    used_token = count_tokens(get_system_prmpt(user_message=user_message))
    # Removed token count logging to save space
    log_str = ""

    logs = sorted(logs, key=lambda x: x.metadatas["timestamp"], reverse=True)

    for log in logs:
        token_req = count_tokens(log.documents)
        used_token += token_req
        if used_token  > MAX_CONTEXT * SAFE_TOKEN_USE_PERCENT:
            break
        log_str += log.documents + "\n"

    return get_system_prmpt(logs=log_str, user_message=user_message)


if __name__ == "__main__":
    result = prompt_template(logs=[], user_message="hello")
    logger.info(f"Prompt template result length: {len(result)} characters")