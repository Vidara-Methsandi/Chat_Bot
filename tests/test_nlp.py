#!/usr/bin/env python3
"""
Test script for the NLP processor
"""
import sys
import os

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from nlp_processor import NLPProcessor

def test_nlp_processor():
    """Test the NLP processor with various inputs."""
    print(" Testing NLP Processor...")
    print("=" * 50)
    
    # Initialize processor
    processor = NLPProcessor()
    
    # Test cases
    test_inputs = [
        "I want to buy apples, milk, and bread",
        "I need some vegetables like carrots and tomatoes",
        "Give me chicken, beef, and some dairy items",
        "I'm looking for cleaning supplies and detergent",
        "Can you help me find chocolate, chips, and soda?",
        "I want eggs, butter, cheese, and yogurt",
        "Show me where I can find coffee and tea",
        "I need frozen pizza and ice cream",
        "toilet paper, soap, and shampoo please",
        "bananas, oranges, grapes, and pineapples"
    ]
    
    for i, user_input in enumerate(test_inputs, 1):
        print(f"\n{i}. Input: '{user_input}'")
        
        # Extract items
        extracted_items = processor.extract_items(user_input)
        print(f"   Extracted items: {extracted_items}")
        
        # Get shelf locations
        results = processor.process_shopping_request(user_input)
        print(f"   Results: {results}")
        
        if results:
            print(" Found locations:")
            for item, shelf in results:
                print(f"      • {item.title()} → {shelf}")
        else:
            print(" No items found")
    
    print("\n" + "=" * 50)
    print("NLP Testing completed!")

if __name__ == "__main__":
    test_nlp_processor()