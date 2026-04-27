from pawpal_system import Pet
import json


class RagService:
	def __init__(self, kb_path: str = "knowledge_base.json"):
		with open(kb_path) as f:
			self._kb = json.load(f)

	def retrieve(self, pet: Pet) -> str:
		species_key = pet.species.lower()
		if species_key not in self._kb:
			species_key = "other"

		data = self._kb[species_key]
		sections = []

		general = data.get("general", [])
		if general:
			sections.append("General Care:\n" + "\n".join(f"- {tip}" for tip in general))

		for task_type, info in data.items():
			if task_type in ("general", "age_notes"):
				continue
			if isinstance(info, dict):
				lines = [f"{task_type}:"]
				if "frequency" in info:
					lines.append(f"  Recommended frequency: {info['frequency']}")
				for tip in info.get("tips", []):
					lines.append(f"  - {tip}")
				sections.append("\n".join(lines))

		age_notes = data.get("age_notes", {})
		if pet.age <= 1 and "puppy" in age_notes:
			sections.append("Age-Specific Notes (Young):\n" + "\n".join(f"- {n}" for n in age_notes["puppy"]))
		elif pet.age >= 7 and "senior" in age_notes:
			sections.append("Age-Specific Notes (Senior):\n" + "\n".join(f"- {n}" for n in age_notes["senior"]))

		return "\n\n".join(sections)
