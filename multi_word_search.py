import json
import os
from Levenshtein import distance

DOCUMENT_FOLDER = "documents"

def show_snippet(filename, query_words, before=1, after=1):

    filepath = os.path.join(DOCUMENT_FOLDER, filename)

    with open(filepath, "r", encoding="utf-8") as file:
        lines = file.readlines()

    normalized_words = [word.lower() for word in query_words]

    for index, line in enumerate(lines):
        line_lower = line.lower()

        if any(word in line_lower for word in normalized_words):
            start = max(0, index - before)
            end = min(len(lines), index + after + 1)
            context_lines = [lines[i].rstrip("\n") for i in range(start, end)]
            return "\n".join(context_lines)

    return "No matching content found."

with open("index.json", "r") as file:
    index = json.load(file)

query = input("Search: ").lower()

words = query.split()

results = None

for word in words:
    if word in index:
        docs = set(index[word])

        if results is None:
            results = docs
        else:
            results = results.intersection(docs)

if results:
    print("\n Found in: ")

    for doc in results:
        print("\nFile:", doc)
        snippet = show_snippet(doc, words)
        print("Snippet:", snippet)

else:
    print("No results found for:", query)

    Corrected_words = []

    for search_word in words:

        best_match = None
        min_distance = float("inf")

        for indexed_word in index.keys():
            dist = distance(search_word, indexed_word)

            if dist < min_distance:
                min_distance = dist
                best_match = indexed_word
            
        if min_distance <=max(4, len(search_word) // 3):
            Corrected_words.append(best_match)
        else:
            Corrected_words.append(search_word)
    
    Corrected_query = " ".join(Corrected_words)
    if Corrected_query != query:
        print("\n Did you mean:", Corrected_query, "?")
    else:
        print("\n No close matches found for:", query)

    results = None

    for word in Corrected_words:

        if word in index:
            docs = set(index[word])

            if results is None:
                results = docs
            else:
                results = results.intersection(docs)
    if results:
        print("\n Found in: ")

        for doc in results:
            print("\nFile:", doc)
            snippet = show_snippet(doc, Corrected_words)
            print("Snippet:", snippet)