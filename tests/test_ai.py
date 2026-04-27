from unittest.mock import MagicMock, patch
from ai_scheduler import AiScheduler
from rag_service import RagService
from pawpal_system import Pet
import pytest
import json

VALID_TASK_TYPES = {"Walking", "Feeding", "Medication", "Grooming", "Other"}
VALID_FREQUENCIES = {"Once", "Daily", "Weekly"}

SAMPLE_TASKS = [
	{"description": "Morning walk", "task_type": "Walking", "hours_from_now": 1, "frequency": "Daily"},
	{"description": "Breakfast", "task_type": "Feeding", "hours_from_now": 2, "frequency": "Daily"},
	{"description": "Evening walk", "task_type": "Walking", "hours_from_now": 10, "frequency": "Daily"},
	{"description": "Dinner", "task_type": "Feeding", "hours_from_now": 12, "frequency": "Daily"},
	{"description": "Brushing", "task_type": "Grooming", "hours_from_now": 6, "frequency": "Weekly"},
]


def _make_mock_model(tasks: list[dict]) -> MagicMock:
	mock_response = MagicMock()
	mock_response.text = json.dumps(tasks)
	mock_model = MagicMock()
	mock_model.generate_content.return_value = mock_response
	return mock_model


# --- RAG retrieval tests (no API key required) ---

def test_rag_retrieves_dog_content():
	svc = RagService()
	pet = Pet(pet_id="P001", name="Rex", species="Dog", age=3, weight=50.0)
	context = svc.retrieve(pet)
	assert "Walking" in context
	assert "Feeding" in context


def test_rag_retrieves_cat_content():
	svc = RagService()
	pet = Pet(pet_id="P002", name="Whiskers", species="Cat", age=5, weight=10.0)
	context = svc.retrieve(pet)
	assert "Feeding" in context
	assert "Grooming" in context


def test_rag_falls_back_for_unknown_species():
	svc = RagService()
	pet = Pet(pet_id="P003", name="Speedy", species="Hamster", age=1, weight=0.2)
	context = svc.retrieve(pet)
	assert len(context) > 0


def test_rag_includes_young_notes_for_puppy():
	svc = RagService()
	pet = Pet(pet_id="P004", name="Tiny", species="Dog", age=0, weight=5.0)
	context = svc.retrieve(pet)
	assert "Young" in context or "puppy" in context.lower()


def test_rag_includes_senior_notes_for_old_cat():
	svc = RagService()
	pet = Pet(pet_id="P005", name="Elder", species="Cat", age=10, weight=12.0)
	context = svc.retrieve(pet)
	assert "Senior" in context


def test_rag_returns_substantial_context_for_all_species():
	svc = RagService()
	for species in ["Dog", "Cat", "Other"]:
		pet = Pet(pet_id="P001", name="Test", species=species, age=3, weight=10.0)
		context = svc.retrieve(pet)
		assert len(context) > 50, f"Expected substantial context for species: {species}"


# --- AI output schema validation (mocked — no API key required) ---

@patch("ai_scheduler.genai.configure")
@patch("ai_scheduler.genai.GenerativeModel")
def test_ai_output_has_required_fields(mock_model_class, mock_configure):
	mock_model_class.return_value = _make_mock_model(SAMPLE_TASKS)
	pet = Pet(pet_id="P001", name="Rex", species="Dog", age=3, weight=50.0)
	tasks = AiScheduler().generate_schedule(pet, context="Some context")

	for task in tasks:
		assert "description" in task
		assert "task_type" in task
		assert "hours_from_now" in task
		assert "frequency" in task


@patch("ai_scheduler.genai.configure")
@patch("ai_scheduler.genai.GenerativeModel")
def test_ai_task_types_are_valid(mock_model_class, mock_configure):
	mock_model_class.return_value = _make_mock_model(SAMPLE_TASKS)
	pet = Pet(pet_id="P001", name="Rex", species="Dog", age=3, weight=50.0)
	tasks = AiScheduler().generate_schedule(pet, context="Some context")

	for task in tasks:
		assert task["task_type"] in VALID_TASK_TYPES, f"Invalid task_type: {task['task_type']}"


@patch("ai_scheduler.genai.configure")
@patch("ai_scheduler.genai.GenerativeModel")
def test_ai_frequencies_are_valid(mock_model_class, mock_configure):
	mock_model_class.return_value = _make_mock_model(SAMPLE_TASKS)
	pet = Pet(pet_id="P001", name="Rex", species="Dog", age=3, weight=50.0)
	tasks = AiScheduler().generate_schedule(pet, context="Some context")

	for task in tasks:
		assert task["frequency"] in VALID_FREQUENCIES, f"Invalid frequency: {task['frequency']}"


@patch("ai_scheduler.genai.configure")
@patch("ai_scheduler.genai.GenerativeModel")
def test_ai_returns_multiple_tasks(mock_model_class, mock_configure):
	mock_model_class.return_value = _make_mock_model(SAMPLE_TASKS)
	pet = Pet(pet_id="P001", name="Rex", species="Dog", age=3, weight=50.0)
	tasks = AiScheduler().generate_schedule(pet, context="Some context")
	assert len(tasks) >= 2


@patch("ai_scheduler.genai.configure")
@patch("ai_scheduler.genai.GenerativeModel")
def test_ai_parser_handles_markdown_wrapped_json(mock_model_class, mock_configure):
	mock_response = MagicMock()
	mock_response.text = "```json\n" + json.dumps(SAMPLE_TASKS) + "\n```"
	mock_model = MagicMock()
	mock_model.generate_content.return_value = mock_response
	mock_model_class.return_value = mock_model

	pet = Pet(pet_id="P001", name="Rex", species="Dog", age=3, weight=50.0)
	tasks = AiScheduler().generate_schedule(pet, context="Some context")
	assert len(tasks) == len(SAMPLE_TASKS)


@patch("ai_scheduler.genai.configure")
@patch("ai_scheduler.genai.GenerativeModel")
def test_ai_descriptions_are_non_empty_strings(mock_model_class, mock_configure):
	mock_model_class.return_value = _make_mock_model(SAMPLE_TASKS)
	pet = Pet(pet_id="P001", name="Rex", species="Dog", age=3, weight=50.0)
	tasks = AiScheduler().generate_schedule(pet, context="Some context")

	for task in tasks:
		assert isinstance(task["description"], str)
		assert len(task["description"]) > 0


@patch("ai_scheduler.genai.configure")
@patch("ai_scheduler.genai.GenerativeModel")
def test_ai_hours_from_now_are_numeric(mock_model_class, mock_configure):
	mock_model_class.return_value = _make_mock_model(SAMPLE_TASKS)
	pet = Pet(pet_id="P001", name="Rex", species="Dog", age=3, weight=50.0)
	tasks = AiScheduler().generate_schedule(pet, context="Some context")

	for task in tasks:
		assert isinstance(task["hours_from_now"], (int, float))


# --- Live consistency tests (require GEMINI_API_KEY; skipped by default) ---
# Run with: python -m pytest tests/test_ai.py --live

@pytest.mark.live
def test_ai_consistency_across_runs():
	"""Same pet profile should produce overlapping task types across two independent calls."""
	svc = RagService()
	pet = Pet(pet_id="P001", name="Rex", species="Dog", age=3, weight=50.0)
	context = svc.retrieve(pet)
	scheduler = AiScheduler()

	run1 = scheduler.generate_schedule(pet, context)
	run2 = scheduler.generate_schedule(pet, context)

	types1 = {t["task_type"] for t in run1}
	types2 = {t["task_type"] for t in run2}
	overlap = types1 & types2

	assert len(overlap) >= 2, f"Inconsistent task types across runs: {types1} vs {types2}"


@pytest.mark.live
def test_ai_dog_always_gets_walking_and_feeding():
	"""A dog's schedule must always include Walking and Feeding tasks."""
	svc = RagService()
	pet = Pet(pet_id="P001", name="Rex", species="Dog", age=3, weight=50.0)
	context = svc.retrieve(pet)
	tasks = AiScheduler().generate_schedule(pet, context)
	types = {t["task_type"] for t in tasks}

	assert "Walking" in types, f"Expected Walking for a dog, got: {types}"
	assert "Feeding" in types, f"Expected Feeding for a dog, got: {types}"


@pytest.mark.live
def test_ai_output_always_passes_full_schema_validation():
	"""Every field in every returned task must conform to the expected schema."""
	svc = RagService()
	pet = Pet(pet_id="P001", name="Luna", species="Cat", age=5, weight=9.0)
	context = svc.retrieve(pet)
	tasks = AiScheduler().generate_schedule(pet, context)

	assert isinstance(tasks, list) and len(tasks) >= 2
	for task in tasks:
		assert task["task_type"] in VALID_TASK_TYPES
		assert task["frequency"] in VALID_FREQUENCIES
		assert isinstance(task["hours_from_now"], (int, float))
		assert isinstance(task["description"], str) and len(task["description"]) > 0
