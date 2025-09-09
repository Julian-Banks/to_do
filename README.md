# Priority To-Do Matrix App

A Streamlit application that combines a to-do list with the Eisenhower Priority Matrix for better task management.

## Features

- ✅ Add and remove tasks
- 📊 Visual priority matrix based on importance and urgency
- ✓ Mark tasks as complete/incomplete
- 📈 Progress tracking
- 🎯 Quadrant-based task categorization

## Installation

### Option 1: Development Installation
1. Clone or download the project
2. Install in development mode with all dependencies:
```bash
pip install -e .
```

### Option 2: Direct Installation
1. Install the project and dependencies:
```bash
pip install .
```

### Option 3: With Development Dependencies
1. Install with development tools (black, pytest, mypy, flake8):
```bash
pip install -e ".[dev]"
```

## Running the Application

### Method 1: Using the installed script
```bash
priority-todo
```

### Method 2: Direct execution
```bash
python main.py
```

### Method 3: Using Streamlit directly
```bash
streamlit run src/app.py
```

## Usage

1. **Add Tasks**: Use the form on the left to add new tasks with decimal precision importance and urgency ratings (1.0-5.0 scale)
2. **Data Persistence**: Tasks are automatically saved to your home directory and persist across app sessions
3. **Manage Tasks**: Check off completed tasks or remove them entirely
4. **Visualize Priorities**: View your tasks plotted on the Eisenhower Matrix on the right
5. **Track Progress**: Monitor completion rates by quadrant and overall statistics
6. **Data Management**: Export tasks to JSON or clear all tasks using the Data Management panel

### Data Storage

Tasks are automatically saved to: `~/.priority_todo_matrix/tasks.json`

## Project Structure

```
project/
├── main.py              # Entry point
├── src/
│   └── app.py          # Main Streamlit application
├── pyproject.toml       # Project configuration and dependencies
└── README.md           # This file
```

## Development

### Code Formatting
```bash
black src/
```

### Type Checking
```bash
mypy src/
```

### Linting
```bash
flake8 src/
```

## The Eisenhower Matrix

- **Do First** (Urgent + Important): Handle immediately
- **Schedule** (Important, Not Urgent): Plan for these
- **Delegate** (Urgent, Not Important): Hand off if possible  
- **Don't Do** (Neither): Eliminate these tasks
