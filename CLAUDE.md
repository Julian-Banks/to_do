# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python Streamlit application called "Priority To-Do Matrix" that combines a to-do list with the Eisenhower Priority Matrix. The app helps users organize tasks by plotting them on a 2D matrix based on importance (x-axis) and urgency (y-axis).

## Commands

### Running the Application
- `source venv/bin/activate && streamlit run src/app.py` - Start the Streamlit development server (recommended)
- `source venv/bin/activate && python main.py` - Run via entry point 
- `priority-todo` - Run using installed console script (after installation)

### Development Dependencies Installation
- `pip install -e ".[dev]"` - Install with development dependencies (black, pytest, mypy, flake8)
- `pip install -e .` - Install in development mode

### Code Quality Tools
- `black src/` - Format code (line length: 100 characters)
- `mypy src/` - Type checking (requires type annotations)
- `flake8 src/` - Linting
- `pytest` - Run tests (framework available but no tests currently exist)

## Architecture

### Core Structure
- `main.py` - Entry point that imports and calls `src.app.main()`
- `src/app.py` - Single-file Streamlit application containing all functionality
- Virtual environment in `venv/` directory

### Key Components in src/app.py
- **Data Persistence**: Tasks saved to `~/.priority_todo_matrix/tasks.json` using JSON format
- **Session State Management**: Streamlit session state handles todo list and UI state
- **Priority Matrix Logic**: Eisenhower Matrix implemented with 4 quadrants based on importance/urgency thresholds (2.5 cutoff)
- **Visualization**: Plotly charts create interactive scatter plot with quadrant backgrounds

### Data Model
Tasks are stored as dictionaries with:
- `id`: UUID string
- `task`: Task description
- `importance`: Float 0.0-5.0
- `urgency`: Float 0.0-5.0  
- `created_at`: ISO timestamp string
- `completed`: Boolean

### UI Layout
Two-column layout:
- Left column: Task management (add/edit/complete/remove tasks)
- Right column: Priority matrix visualization and statistics

## Dependencies
- streamlit>=1.28.0 (main framework)
- pandas>=1.5.0 (data handling)
- plotly>=5.15.0 (charts and visualization)
- Standard library: uuid, json, datetime, pathlib