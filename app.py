from pawpal_system import Owner, Pet, Task, Scheduler, Appointment
from datetime import datetime, timedelta
from ai_scheduler import AiScheduler
from rag_service import RagService
import streamlit as st
import uuid

st.set_page_config(page_title="PawPal+", page_icon="🐾", layout="centered")

st.title("🐾 PawPal+")
st.caption("AI-powered pet care planning — powered by RAG + Gemini")

if "owner" not in st.session_state:
	st.session_state.owner = Owner(user_id="U001", name="Jordan")

if "scheduler" not in st.session_state:
	st.session_state.scheduler = Scheduler()

if "rag_svc" not in st.session_state:
	st.session_state.rag_svc = RagService()

if "ai_svc" not in st.session_state:
	st.session_state.ai_svc = AiScheduler()

all_pets = st.session_state.owner.view_all_pets()

# --- Section 1: Manage Pets ---
st.subheader("1. Manage Pets")

owner_name = st.text_input("Owner name", value=st.session_state.owner.name)
if owner_name != st.session_state.owner.name:
	st.session_state.owner.name = owner_name

col_pet_name, col_species, col_age, col_weight = st.columns(4)
with col_pet_name:
	pet_name = st.text_input("Pet name", value="Mochi")
with col_species:
	species = st.selectbox("Species", ["Dog", "Cat", "Other"])
with col_age:
	age = st.number_input("Age", min_value=0, value=2)
with col_weight:
	weight = st.number_input("Weight (lbs)", min_value=0.0, value=12.5)

if st.button("Add Pet"):
	pet_id = f"P_{str(uuid.uuid4())[:6]}"
	st.session_state.owner.add_pet({
		"pet_id": pet_id,
		"name": pet_name,
		"species": species,
		"age": age,
		"weight": weight
	})
	st.success(f"Added {pet_name} to your pets!")
	st.rerun()

st.markdown("**Your Current Pets:**")
if all_pets:
	for pet in all_pets:
		st.write(f"- {pet.get_details()} (ID: {pet.pet_id})")
else:
	st.info("No pets added yet.")

st.divider()

# --- Section 2: Generate AI Care Schedule ---
st.subheader("2. Generate AI Care Schedule")
st.caption("Uses your pet's profile + a pet care knowledge base to generate a personalized daily schedule via Gemini.")

if not all_pets:
	st.warning("Add a pet above to generate an AI schedule.")
else:
	pet_options = {pet.name: pet for pet in all_pets}
	selected_name = st.selectbox("Select a pet", list(pet_options.keys()), key="ai_pet_select")
	selected_pet = pet_options[selected_name]

	if st.button("Generate AI Schedule"):
		with st.spinner(f"Retrieving knowledge base context for {selected_pet.name}..."):
			context = st.session_state.rag_svc.retrieve(selected_pet)

		with st.spinner(f"Asking Gemini to build a schedule for {selected_pet.name}..."):
			try:
				ai_tasks = st.session_state.ai_svc.generate_schedule(selected_pet, context)
				st.session_state["last_ai_tasks"] = ai_tasks
				st.session_state["last_ai_pet_id"] = selected_pet.pet_id
				st.session_state["last_ai_pet_name"] = selected_pet.name
			except Exception as e:
				st.error(f"AI generation failed: {e}")
				st.session_state.pop("last_ai_tasks", None)

	if "last_ai_tasks" in st.session_state:
		tasks = st.session_state["last_ai_tasks"]
		pet_name_display = st.session_state.get("last_ai_pet_name", "your pet")
		st.markdown(f"**Suggested schedule for {pet_name_display}:**")

		for task in tasks:
			due = datetime.now() + timedelta(hours=task["hours_from_now"])
			st.markdown(
				f"- **{task['task_type']}** ({task['frequency']}): {task['description']} "
				f"— due at {due.strftime('%I:%M %p')}"
			)

		if st.button("Add These Tasks to My Schedule"):
			pet_id = st.session_state["last_ai_pet_id"]
			for task in st.session_state["last_ai_tasks"]:
				task_id = f"T_{str(uuid.uuid4())[:6]}"
				due = datetime.now() + timedelta(hours=task["hours_from_now"])
				new_task = Task(
					task_id=task_id,
					pet_id=pet_id,
					description=task["description"],
					due_date_time=due,
					task_type=task["task_type"],
					frequency=task["frequency"]
				)
				st.session_state.scheduler.tasks.append(new_task)

			count = len(st.session_state["last_ai_tasks"])
			st.success(f"Added {count} AI-generated tasks to your schedule!")
			st.session_state.pop("last_ai_tasks", None)
			st.rerun()

st.divider()

# --- Section 3: Schedule Tasks ---
st.subheader("3. Schedule Tasks")
st.caption("Add tasks manually and tie them to a specific pet.")

if not all_pets:
	st.warning("Please add a pet above before scheduling tasks!")
else:
	col1, col2, col3, col4 = st.columns(4)
	with col1:
		task_title = st.text_input("Task description", value="Morning walk")
	with col2:
		col2_1, col2_2 = st.columns(2)
		with col2_1:
			task_type = st.selectbox("Type", ["Walking", "Feeding", "Medication", "Grooming", "Other"])
		with col2_2:
			frequency = st.selectbox("Freq", ["Once", "Daily", "Weekly"])
	with col3:
		pet_options = {pet.name: pet.pet_id for pet in all_pets}
		selected_pet_name = st.selectbox("Which Pet?", list(pet_options.keys()))
		selected_pet_id = pet_options[selected_pet_name]
	with col4:
		time_offset = st.number_input("Hours from now", min_value=-24, max_value=72, value=1)

	if st.button("Add Task"):
		task_id = f"T_{str(uuid.uuid4())[:6]}"
		due_time = datetime.now() + timedelta(hours=time_offset)
		new_task = Task(
			task_id=task_id,
			pet_id=selected_pet_id,
			description=task_title,
			due_date_time=due_time,
			task_type=task_type,
			frequency=frequency
		)
		st.session_state.scheduler.tasks.append(new_task)
		st.success(f"Added {frequency} task: '{task_title}' for {selected_pet_name}!")

		conflicts = st.session_state.scheduler.detect_conflicts()
		for warning in conflicts:
			st.error(f"🚨 {warning}")

if st.session_state.scheduler.tasks:
	st.write("**Current Tasks:**")
	for t in st.session_state.scheduler.sort_tasks_by_time(st.session_state.scheduler.tasks):
		target_pet = next((p.name for p in all_pets if p.pet_id == t.pet_id), "Unknown")
		status_color = "🟢" if t.get_status() == "Completed" else "🟡" if t.get_status() == "Pending" else "🔴"
		col_disp, col_btn = st.columns([4, 1])
		with col_disp:
			st.write(f"{status_color} **{t.task_type}**: {t.description} (*{target_pet}*) — Due: {t.due_date_time.strftime('%b %d %I:%M %p')}")
		with col_btn:
			if t.get_status() != "Completed":
				if st.button("Complete", key=t.task_id):
					st.session_state.scheduler.complete_task(t.task_id)
					st.rerun()
else:
	st.info("No tasks yet. Add one above or generate an AI schedule.")

st.divider()

# --- Section 4: Today's Plan ---
st.subheader("4. Today's Plan (Filtered View)")

if st.button("View Today's Active Schedule"):
	today = datetime.now().date()
	daily_pending = [t for t in st.session_state.scheduler.filter_tasks(status="Pending") if t.due_date_time.date() == today]
	daily_overdue = [t for t in st.session_state.scheduler.filter_tasks(status="Overdue") if t.due_date_time.date() == today]
	tasks_today = daily_pending + daily_overdue

	st.markdown(f"### Priority Active View for {today.strftime('%B %d, %Y')}")

	if not tasks_today:
		st.success("You are all caught up for today! No active tasks pending.")
	else:
		for t in st.session_state.scheduler.sort_tasks_by_time(tasks_today):
			target_pet = next((p.name for p in all_pets if p.pet_id == t.pet_id), "Unknown")
			if t.get_status() == "Overdue":
				st.error(f"⌛ [{t.due_date_time.strftime('%I:%M %p')}] {target_pet} ({t.task_type}): {t.description} — OVERDUE")
			else:
				st.info(f"⏳ [{t.due_date_time.strftime('%I:%M %p')}] {target_pet} ({t.task_type}): {t.description} — PENDING")
