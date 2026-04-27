# PawPal+

You are building **PawPal+**, a Streamlit app that helps a pet owner plan care tasks for their pet.

## Original Project (Module 2)

PawPal+ was originally designed for a pet owner who needed help staying on top of pet care. You could add pets, create tasks, and get a daily plan sorted by time. The scheduling logic was all done manually, without AI assistance.

## Title and Summary

**PawPal+ AI** extends the original system with a RAG retrieval layer queries a structured pet care knowledge base and a Gemini 3.1 Pro agent that generates a personalized daily task schedule.

## Architecture Overview

When an owner selects a pet, the RAG system pulls relevant care guidelines from the knowledge_base.json file based on species and age. That context is then passed with the pet's profile into Gemini 3.1 Pro, which returns a list of suggested tasks. The owner can then review them in the web app then choose whether to add them to their schedule.

Mermaid diagram in assets/system-diagram.png.

## Setup Instructions

### Running PawPal+ AI
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export GEMINI_API_KEY=your_key_here
streamlit run app.py
```

### Testing PawPal+ AI

This project is backed by a robust suite of unit tests utilizing the python `pytest` library! To verify the system's logic algorithms are behaving correctly natively inside your terminal, run:
```bash
python -m pytest tests/test_pawpal.py
```


## Sample Interactions

1. I added a pet dog named Mochi. When I clicked on generate AI schedule, Gemini suggested I first walk Mochi, feed him breakfast, give him playime, take for evening walk, give dinner, then do a coat brush.

2. I added a pet cat named Gremlin. When I clicked on generate AI schedule, Gemini suggested I first feed Gremlin in the morning, scoop the literbox, give Gremlin playtime, feed measured portion of food for dinner, then give a coat brush.

3. I added a pet parrot named John. When I clicked on generate AI schedule, Gemini suggested I first feed him with appropriate food and water, clean his cage and look for illnesses, dust his feathers, provide some social interaction, give dinner, and update a health journal.

## Design Decisions

I kept the knowledge base as a plain JSON file to keep things organized. The data I have is static, and didn't think I needed a full pipeline for knowledge to enter the knowledge base. For testing, most tests can run without an API key by mocking Gemini, setup with Claude Code, but there is a flag you can use when you want to use the real model in tests. I also wanted human in the loop agentic features. Gemini cannot automatically add tasks to your scheduler, the user has to approve them first.

## Testing Summary

What worked was the RAG system providing care suggestions that actually aligned with the pet's species and age. What didn't work as well originally was Gemini consistently returning markdown formatted text. Even when I told it not to use it, it would still wrap the output in code fences sometimes. What I learned is that I need to be more specific in how I prompt the model to make sure I get plaintext output every time.

# Sample Input

![Sample AI Schedule](assets/sample_schedule.png)

The suggested tasks are generated in one shot, but the user has the ability to accept these tasks and add them to the schedule if they approve of them.

## Reflection

The knowledge base only covers dogs and cats, so anything else gets generic advice, which is a real limitation. Someone could also take Gemini's suggestions as medical fact, so the approval step before adding tasks is there for that reason. What surprised me was that Gemini still gave a confident schedule for John the parrot even though there was no parrot data, which showed me the model will sound sure of itself even when it's mostly guessing. Claude Code was helpful for setting up the test structure, but it initially wrote the scheduler using the Anthropic SDK instead of Gemini and I had to correct it, which was a good reminder that AI tools don't always know what you actually need.
