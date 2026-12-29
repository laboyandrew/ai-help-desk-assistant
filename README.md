# AI Help Desk Assistant

Three AI steps work together to sort an IT support ticket, find a fix, and check the answer. A person always makes the final call.

## How It Works

```
New ticket
    ↓
AI 1: sorts it by type and urgency
    ↓
Search: finds matching troubleshooting guides
    ↓
AI 2: writes a reply using one guide
    ↓
AI 3: checks the reply against the guide
    ↓
A person approves it or escalates it
    ↓
Saved to a SQL database
```

## Safety Rules

* Security tickets always go to a person.
* If no guide matches, the ticket is escalated.
* The AI runs on your own computer, so tickets stay private.

## Built With

Python, SQLite, and Ollama. No extra Python packages are needed.

## How to Run

1. Install [Python](https://www.python.org/downloads/) 3.10 or newer and [Ollama](https://ollama.com/download).
2. Download the AI model:

```
ollama pull llama3.2
```

3. Start the assistant from this folder:

```
python main.py
```

## Testing

Test the workflow (Ollama is not needed):

```
python -m unittest discover tests
```

Measure how well AI 1 sorts the 20 sample tickets:

```
python evaluate.py
```

## Results

Tested on 20 sample tickets with the llama3.2 model.

| | First version | After the security rule |
|---|---|---|
| Correct type | 100% | 100% |
| Correct urgency | 90% | 95% |

**What I changed:** the AI sometimes marked security problems as medium urgency. I added a rule in the code that makes them high every time.

**Limits:** this is a small set of clear sample tickets, so real ones will be harder.

## Files

| File | What it does |
|---|---|
| `main.py` | Takes tickets and asks a person to decide |
| `agents.py` | The three AI steps and the order they run in |
| `guides.py` | Searches the troubleshooting guides |
| `llm.py` | Talks to the AI model |
| `database.py` | Saves tickets and decisions |
| `evaluate.py` | Measures accuracy |
