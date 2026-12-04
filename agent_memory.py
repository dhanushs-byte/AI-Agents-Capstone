
from memory.memory_store import (
    store_fact,
    retrieve_facts,
    list_facts,
    delete_fact,
    delete_all_facts
)


class AgentMemory:

    def __init__(self, window_size=6):
        self.messages = []
        self.window_size = window_size

    # Short-term memory
    def add_message(self, role, content):

        self.messages.append({
            "role": role,
            "content": content
        })

        self.messages = self.messages[-self.window_size:]

    def get_messages(self):
        return self.messages

    # Long-term memory
    def learn(self, facts):

        for fact in facts[:3]:
            store_fact(fact)

    def remember(self, query):
        return retrieve_facts(query, limit=3)

    def build_system_prompt(self, query):

        facts = self.remember(query)

        memory_text = "\n".join(
            f"- {fact}" for fact in facts
        )

        return f"""
You are a helpful business assistant.

Relevant remembered facts:
{memory_text}

Use these facts only when relevant.
Do not invent missing information.
"""

    def show_facts(self):

        records = list_facts()

        for record in records:
            print("\nID:", record.id)
            print("Fact:", record.payload["fact"])
            print(
                "Created:",
                record.payload["created_at"]
            )
            print(
                "Expires:",
                record.payload["expires_at"]
            )

    def remove_fact(self, fact_id):
        delete_fact(fact_id)

    def clear_memory(self):
        delete_all_facts()


def demo():

    memory = AgentMemory(window_size=6)

    print("\n========== FIRST RUN ==========")

    memory.add_message(
        "user",
        "The company manager is Priya."
    )

    memory.learn([
        "The company manager is Priya.",
        "Monthly sales are recorded in rupees."
    ])

    print("Learned facts stored.")

    print("\n========== SECOND RUN ==========")

    memory2 = AgentMemory()

    prompt = memory2.build_system_prompt(
        "Who is the company manager?"
    )

    print("Retrieved system prompt:")
    print(prompt)

    print("\n========== MEMORY LIST ==========")

    memory2.show_facts()

if __name__ == "__main__":
    from memory.memory_store import (
        remove_duplicate_facts,
        close_memory
    )

    try:
        remove_duplicate_facts()
        demo()
    finally:
        close_memory()