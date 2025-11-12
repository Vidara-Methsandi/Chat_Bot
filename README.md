Supermarket Assistant Chatbot
An intelligent chatbot application for supermarket environments using Natural Language Processing (NLP). The chatbot helps customers identify shelf locations of requested goods and generates printable shopping lists.

## Features

Natural Language Processing: Extracts items from conversational input
Multiple Interfaces: Web UI, CLI
PDF Generation: Creates printable shopping lists
Session Management: Remembers items across conversation
Fuzzy Matching: Handles spelling mistakes and variations
Real-time Chat: Interactive web interface with typing indicators

## Technology Stack

Backend: Python FastAPI
NLP: spaCy with English language model
PDF Generation: ReportLab
Frontend: HTML/CSS/JavaScript
Database: JSON file

## Prerequisites

Python 3.8 or higher
VS Code or any text editor
Terminal/Command Prompt access

Installation & Setup

1. Download Project and open it in VS code or any other python ide

2. Set Up Virtual Environment

   python -m venv venv

# Activate virtual environment

# Windows:

venv\Scripts\activate

# Mac/Linux:

source venv/bin/activate

3. Install Dependencies
   pip install -r requirements.txt

# Download spaCy language model

python -m spacy download en_core_web_sm

4. Running the Application

1st method: Web Interface:
Start the web server
python chatbot.py

# Open browser and go to:

# http://localhost:8000 (or use the port that you are using insted of 8000)

2nd method: Command Line Interface
bash# Run CLI version
python cli_chatbot.py

## Usage Example

Web Interface

Open http://localhost:8000 in your browser
Type: "I need apples, milk, and bread"
Chatbot responds with shelf locations
Continue adding items or say "done" to generate PDF

CLI Interface
You: I want fruits and vegetables
Bot: Found 2 new item(s):
Fruits → A1
Vegetables → A2

You: done
Bot: PDF Generated Successfully!

## Available Products

The chatbot recognizes items in these categories:

Fruits (Shelf A1): apples, bananas, oranges, grapes, etc.
Vegetables (Shelf A2): carrots, broccoli, tomatoes, potatoes, etc.
Dairy (Shelf B1): milk, cheese, butter, yogurt, etc.
Meat (Shelf B2): chicken, beef, fish, salmon, etc.
Bakery (Shelf C1): bread, biscuits, cookies, cake, etc.
Beverages (Shelf C2): water, juice, coffee, tea, etc.
Cleaning (Shelf D1): detergent, soap, shampoo, etc.
Snacks (Shelf D2): chips, chocolate, nuts, candy, etc.

## NLP Techniques Used

Tokenization: Breaking text into individual words
Part-of-Speech Tagging: Identifying nouns (likely products)
Lemmatization: Converting words to base form (apples → apple)
Named Entity Recognition: Identifying product entities
Stop Word Removal: Filtering out common words
Fuzzy Matching: Handling spelling variations and mistakes

GET / - Web interface
POST /chat - Main chat endpoint
GET /session/{session_id} - Get session items
DELETE /session/{session_id} - Clear session
GET /download/{filename} - Download PDF files
GET /docs - API documentation

## Extending the Application

Adding New Products:
Edit products.json to add new categories or items.
Adding New NLP Features:
Modify nlp_processor.py to include additional processing techniques.
Customizing UI:
Edit templates/index.html to change the web interface appearance.

## Testing

Test individual components using test_nlp.py
