import ollama
import chromadb
import os


class AIHelper:
    def __init__(self):
        # 1. Створюємо локальну базу даних для збереження нотаток
        self.client = chromadb.PersistentClient(path="./ai_db")
        self.collection = self.client.get_or_create_collection("my_notes")

    def add_or_update_note(self, note_id, text):
        # Зберігаємо текст нотатки в базу
        self.collection.upsert(
            documents=[text],
            ids=[str(note_id)]
        )

    def ask_ai(self, user_query):
        results = self.collection.query(query_texts=[user_query], n_results=2)
        context = " ".join(results['documents'][0]) if results['documents'][0] else "Немає контексту."

        # Ми додаємо інструкцію "Відповідай українською мовою"
        system_instruction = "Ти — корисний помічник. Відповідай виключно українською мовою."

        prompt = f"""
        Ось мої нотатки: {context}
        Використовуючи ці нотатки, дай відповідь на запитання: {user_query}
        """

        response = ollama.chat(model='llama3', messages=[
            {'role': 'system', 'content': system_instruction},
            {'role': 'user', 'content': prompt},
        ])
        return response['message']['content']