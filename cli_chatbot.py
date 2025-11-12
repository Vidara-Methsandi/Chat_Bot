#!/usr/bin/env python3
"""
Command Line Interface for the Supermarket Chatbot
"""

from nlp_processor import NLPProcessor
from pdf_generator import PDFGenerator
import os

class CLIChatbot:
    def __init__(self):
        """Initialize the CLI chatbot."""
        self.nlp_processor = NLPProcessor()
        self.pdf_generator = PDFGenerator()
        self.shopping_list = []
        
    def print_header(self):
        """Printing chatbot header."""
        print("SUPERMARKET ASSISTANT CHATBOT")
        print("="*60)
        print("Welcome! I can help you to find shelf locations for your items.")
        print("Type your shopping list or 'help' for commands.")
        print("Type 'done' to generate your shopping list PDF.")
        print("Type 'quit' to exit.")
        print("-"*60)
        
    def print_help(self):
        """Print helping information for the user."""
        print("\n AVAILABLE COMMANDS:")
        print("  • Type items you want to buy (e.g., 'apples, milk, bread')")
        print("  • 'list' - Show current shopping list")
        print("  • 'clear' - Clear current shopping list")
        print("  • 'done' - Generate PDF shopping list")
        print("  • 'categories' - Show available product categories")
        print("  • 'help' - Show this help")
        print("  • 'quit' - Exit the chatbot")
        
    def show_categories(self):
        """Showing available product categories."""
        print("\n AVAILABLE CATEGORIES:")
        categories = self.nlp_processor.products_db['products']
        for category, info in categories.items():
            print(f"  • {category.title().replace('_', ' ')}: {info['shelf']}")
            # Showing some example items
            examples = info['items'][:3]  # Showing first 3 items
            print(f"    Examples: {', '.join(examples)}")
        print()
        
    def show_current_list(self):
        """Showing current shopping list to the user."""
        if not self.shopping_list:
            print("\n Your shopping list is empty.")
        else:
            print(f"\n YOUR CURRENT SHOPPING LIST ({len(self.shopping_list)} items):")
            print("-" * 40)
            for i, (item, shelf) in enumerate(self.shopping_list, 1):
                print(f"  {i}. {item.title()} → {shelf}")
        print()
        
    def process_user_input(self, user_input):
        """Processing user input and returning response."""
        user_input = user_input.strip().lower()
        
        # Handle commands
        if user_input in ['quit', 'exit', 'bye']:
            return 'quit'
        elif user_input == 'help':
            self.print_help()
            return 'continue'
        elif user_input == 'list':
            self.show_current_list()
            return 'continue'
        elif user_input == 'clear':
            self.shopping_list = []
            print("\n Shopping list cleared!")
            return 'continue'
        elif user_input == 'categories':
            self.show_categories()
            return 'continue'
        elif user_input in ['done', 'finish', 'generate']:
            return 'generate_pdf'
        
        # Process shopping items
        found_items = self.nlp_processor.process_shopping_request(user_input)
        
        if not found_items:
            print("\n I couldn't find any items in your request.")
            print("Please give more specificly, like: 'I need apples and milk'")
            print("Or type 'categories' to see what's available.")
            return 'continue'
        
        # Add items to shopping list
        new_items = []
        for item, shelf in found_items:
            # Check if item already in list
            if (item, shelf) not in self.shopping_list:
                self.shopping_list.append((item, shelf))
                new_items.append((item, shelf))
        
        # Show response
        if new_items:
            print(f"\n Found {len(new_items)} new item(s):")
            for item, shelf in new_items:
                print(f"   {item.title()} → {shelf}")
        else:
            print("\n All these items are already in your list.")
        
        print(f"\n Total items in your list: {len(self.shopping_list)}")
        return 'continue'
        
    def generate_pdf(self):
        """Generate PDF shopping list."""
        if not self.shopping_list:
            print("\n Your shopping list is empty! Please add some items first.")
            return
            
        try:
            pdf_filename = self.pdf_generator.generate_shopping_list(self.shopping_list)
            print(f"\n PDF Generated Successfully!")
            print(f"   File: {os.path.basename(pdf_filename)}")
            print(f"   Full path: {pdf_filename}")
            print(f"   Total items: {len(self.shopping_list)}")
            
            # Clear the list after generating PDF
            self.shopping_list = []
            print("\n Shopping list cleared. You can enter new items!")
            
        except Exception as e:
            print(f"\n Error generating PDF: {str(e)}")
    
    def run(self):
        """Main loop."""
        self.print_header()
        
        while True:
            try:
                user_input = input("\n You: ").strip()
                
                if not user_input:
                    continue
                    
                result = self.process_user_input(user_input)
                
                if result == 'quit':
                    print("\n Thank you for using the Supermarket Assistant!")
                    print("Have a great day shopping! \n")
                    break
                elif result == 'generate_pdf':
                    self.generate_pdf()
                    
            except KeyboardInterrupt:
                print("\n\n Goodbye! Thanks for using Supermarket Assistant!")
                break
            except Exception as e:
                print(f"\n Error: {str(e)}")
                print("Please try again or type 'help' for assistance.")

if __name__ == "__main__":
    chatbot = CLIChatbot()
    chatbot.run()