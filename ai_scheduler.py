from pawpal_system import Pet
import google.generativeai as genai
import os
import json

SYSTEM_PROMPT = """You are a certified pet care specialist and daily scheduling assistant.

Your job is to generate a practical, species-appropriate daily care schedule for a pet based on their profile and the provided knowledge base context.

Respond with ONLY a valid JSON array. Each element must be an object with exactly these fields:
- "description": string — a short, clear task description (e.g. "Morning walk", "Breakfast feeding")
- "task_type": string — must be exactly one of: "Walking", "Feeding", "Medication", "Grooming", "Other"
- "hours_from_now": number — when the task should occur, as hours offset from now. Spread tasks realistically across the day (e.g. 1, 4, 8, 12, 16). Use positive numbers only.
- "frequency": string — must be exactly one of: "Once", "Daily", "Weekly"

Generate 4-7 tasks that cover the pet's core daily needs based on their species, age, and weight. Do not include markdown, explanations, or any text outside the JSON array."""


class AiScheduler:
	def __init__(self):
		genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
		self._model = genai.GenerativeModel(
			model_name="gemini-3.1-pro-preview",
			system_instruction=SYSTEM_PROMPT
		)

	def generate_schedule(self, pet: Pet, context: str) -> list[dict]:
		prompt = (
			f"Pet Profile:\n"
			f"  Name: {pet.name}\n"
			f"  Species: {pet.species}\n"
			f"  Age: {pet.age} years\n"
			f"  Weight: {pet.weight} lbs\n\n"
			f"Knowledge Base Context:\n{context}\n\n"
			f"Generate a daily care schedule for {pet.name}."
		)

		response = self._model.generate_content(prompt)
		raw = response.text.strip()

		if raw.startswith("```"):
			raw = raw.split("```")[1]
			if raw.startswith("json"):
				raw = raw[4:]
			raw = raw.strip()

		return json.loads(raw)
