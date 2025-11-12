import spacy
import json
import re
from typing import List, Dict, Tuple
from difflib import get_close_matches


class NLPProcessor:
    def __init__(self, products_file: str = "products.json"):
        """Initialize the NLP processor with spaCy model and product database."""
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Please install the English model: python -m spacy download en_core_web_sm")
            raise

        # Load product database
        with open(products_file, 'r') as f:
            self.products_db = json.load(f)

        # Create a flat mapping of items to shelf locations
        self.item_to_shelf = self._create_item_mapping()

        # Create list of all known items for spell checking
        self.all_items = list(self.item_to_shelf.keys())

    def _create_item_mapping(self) -> Dict[str, str]:
        """Create a mapping from items and categories to shelf locations."""
        mapping = {}
        for category, info in self.products_db['products'].items():
            shelf = info['shelf']

            # Add category itself (Text Normalization)
            mapping[self._normalize_item(category)] = shelf

            # Also add plural form of category
            mapping[self._normalize_item(category + "s")] = shelf

            # Add items inside category
            for item in info['items']:
                normalized_item = self._normalize_item(item)
                mapping[normalized_item] = shelf
        return mapping

    def _spell_check_item(self, item: str) -> str:
        """Check spelling and return the closest match if found."""
        item_lower = item.lower().strip()

        if item_lower in self.all_items:
            return item_lower

        # Try close matches
        close_matches = get_close_matches(item_lower, self.all_items, n=1, cutoff=0.8)
        if close_matches:
            return close_matches[0]

        # Try partial similarity
        for known_item in self.all_items:
            if self._similarity_score(item_lower, known_item) > 0.85:
                return known_item

        return item_lower

    def _handle_compound_items(self, user_input: str) -> List[str]:
        """Handle compound items like 'canned beans', 'frozen pizza', etc."""
        compound_items = []
        text_lower = user_input.lower()

        compound_patterns = [
            'canned beans', 'canned tomatoes', 'tuna can',
            'frozen vegetables', 'frozen pizza', 'frozen chicken', 'frozen fish',
            'ice cream', 'toilet paper', 'energy drink', 'soft drink'
        ]

        for compound in compound_patterns:
            if compound in text_lower:
                compound_items.append(compound)

        return compound_items  # fixed return

    def _similarity_score(self, str1: str, str2: str) -> float:
        """Calculate similarity score between two strings."""
        if not str1 or not str2:
            return 0.0

        common_misspellings = {
            'chiken': 'chicken',
            'chicen': 'chicken',
            'appl': 'apple',
            'tomatoe': 'tomato',
            'potatoe': 'potato',
            'chesse': 'cheese',
            'chese': 'cheese',
            'chocolat': 'chocolate',
            'cocolate': 'chocolate',
            'yogart': 'yogurt',
            'bannana': 'banana',
            'bannanas': 'banana'
        }

        if str1 in common_misspellings and common_misspellings[str1] == str2:
            return 1.0

        set1, set2 = set(str1), set(str2)
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))

        return intersection / union if union else 0.0

    def _normalize_item(self, item: str) -> str:
        """Normalize item name (handle plurals, variations) using spaCy lemmatization."""
        item = item.lower().strip()
        doc = self.nlp(item)
        lemmas = [token.lemma_.lower() for token in doc]
        return lemmas[0] if lemmas else item

    def extract_items(self, user_input: str) -> List[str]:
        """Extract product items from user input using NLP techniques."""
        cleaned_input = self._clean_input(user_input)

        # First: check compound items
        compound_items = self._handle_compound_items(cleaned_input)
        doc = self.nlp(cleaned_input)

        extracted_items = []

        # Method 1: POS tagging
        for token in doc:
            if (token.pos_ in ['NOUN', 'PROPN']
                and not token.is_stop
                and not token.is_punct
                and len(token.text) > 2):
                item = self._normalize_item(token.text)
                extracted_items.append(item)

        # Method 2: Direct lookup with spell checking
        words = re.findall(r'\b\w+\b', cleaned_input.lower())
        compound_words = set()
        for compound in compound_items:
            compound_words.update(compound.split())

        for word in words:
            if len(word) > 2 and word not in compound_words:
                corrected_item = self._spell_check_item(word)
                normalized_item = self._normalize_item(corrected_item)
                if normalized_item in self.all_items:
                    extracted_items.append(normalized_item)

        # Remove duplicates while keeping order
        unique_items = []
        seen = set()

        # Add compound items first
        for item in compound_items:
            if item in self.all_items and item not in seen:
                unique_items.append(item)
                seen.add(item)

        # Then add other items
        for item in extracted_items:
            if item in self.all_items and item not in seen:
                unique_items.append(item)
                seen.add(item)

        return unique_items

    def _clean_input(self, text: str) -> str:
        """Clean and preprocess user input."""
        text = re.sub(r'\s+', ' ', text.strip())
        text = re.sub(
            r'\b(i want to buy|i need|i would like|give me|find me|and|show me|foods|goods)\b',
            ' ', text, flags=re.IGNORECASE
        )
        text = re.sub(r'[^\w\s,]', ' ', text)
        return text

    def find_shelf_locations(self, items: List[str]) -> List[Tuple[str, str]]:
        """Find shelf locations for extracted items."""
        results = []
        for item in items:
            normalized_item = self._normalize_item(item)
            if normalized_item in self.item_to_shelf:
                shelf = self.item_to_shelf[normalized_item]
                results.append((normalized_item, shelf))
        return results

    def process_shopping_request(self, user_input: str) -> List[Tuple[str, str]]:
        """Main method to process user shopping request."""
        extracted_items = self.extract_items(user_input)
        return self.find_shelf_locations(extracted_items)
