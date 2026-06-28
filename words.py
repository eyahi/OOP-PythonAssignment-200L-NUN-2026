import os

def load_words():
    """Reads the dictionary text file and returns a list of valid words."""
    word_list = []
    
    current_dir = os.path.dirname(__file__)
    file_path = os.path.join(current_dir, 'words.txt')
    
    try:
        with open(file_path, 'r') as file:
            for line in file:
                word = line.strip().upper()
                
                if len(word) == 5 and word.isalpha():
                    word_list.append(word)
                    
    except FileNotFoundError:
        # Fallback just in case you delete words.txt by accident
        print("WARNING: 'words.txt' not found! Using fallback list.")
        return ["APPLE", "TRAIN", "HOUSE", "SMART", "DEBUG"]
        
    return word_list

word_list = load_words()