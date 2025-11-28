# token search explanation:
# The sentence is brought to tokens and is being simplified in both languages to search for common words. 
# The functions is triggered with the sentnece and also with the result, the output is an explanation. 

import re
import nltk
from nltk.stem.snowball import SnowballStemmer
from nltk.corpus import stopwords
from langdetect import detect
import json

# Initialize stemmers and stopwords
stemmer_english = SnowballStemmer("english")
stemmer_german = SnowballStemmer("german")
stop_words_english = set(stopwords.words('english'))
stop_words_german = set(stopwords.words('german'))

def load_rejection_cases(language):
    filename = f"json_files/case_rejection_{language}.json"
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            content = file.read()
            return json.loads(content)
    except Exception as e:
        print(f"Error loading or parsing {filename}: {e}")
        raise

# Usage
try:
    case_rejection_german = load_rejection_cases('german')
    case_rejection_english = load_rejection_cases('english')
except Exception as e:
    print(f"Failed to load JSON data: {e}")


# Preprocess text in English
def preprocess_text_english(text):
    text = re.sub(r'[^\w\s]', '', text).lower()
    words = nltk.word_tokenize(text)
    return ' '.join([stemmer_english.stem(word) for word in words if word not in stop_words_english])

# Preprocess text in German
def preprocess_text_german(text):
    text = re.sub(r'[^\w\s]', '', text).lower()
    words = nltk.word_tokenize(text)
    return ' '.join([stemmer_german.stem(word) for word in words if word not in stop_words_german])

# Unified explanation function for both English and German
def explain_activity(text, language):
    collection_reasons = []
    sentence_stemmed = preprocess_text_english(text) if language == 'en' else preprocess_text_german(text)
    
    # Choose the correct case set based on language
    case_rejection = case_rejection_english if language == 'en' else case_rejection_german
    
    for case, details in case_rejection.items():
        for word in details["words"]:
            word_stemmed = preprocess_text_english(word) if language == 'en' else preprocess_text_german(word)
            if word_stemmed in sentence_stemmed:
                collection_reasons.append(details["warning"])
                break  # Only add one reason per matched word set
    return collection_reasons

# Function to determine the language and provide rejection reasons
def provide_rejection_reasons(activity):
    try:
        # Detect the language of the activity
        language = detect(activity)

        # Ensure the text is either in English or German
        if language not in ['en', 'de']:
            return {"Rejection Reasons": ["Es gab einen Fehler bei der Formulierung des Ablehnungsgrundes. Bitte beachten Sie die Unternehmensrichtlinien, um zu verstehen, warum diese Aktivität nicht konform sein konnte."]}

        # Explain the activity based on language, in case the reasons arrayis empty add a general rejection explanation. 
        reasons = explain_activity(activity, language)
        # Check if the reasons array is empty and append the text if it is
        if not reasons:  # This checks if the list is empty
            reasons.append(
                "Die Tätigkeit ist möglicherweise zu vage oder unklar formuliert. Es könnte auch sein, dass sie keinen Bezug zu technischer Arbeit hat, sondern mit administrativer Arbeit verbunden ist, was häufig vorkommt. Kommunizieren Sie mit der Projektteamleitung, um zu klären, ob dies eine valide Tätigkeit für die Beraterrolle ist."
            )
        return {"Rejection Reasons": reasons}
    except Exception as e:
        return f"An error occurred: {str(e)}"

