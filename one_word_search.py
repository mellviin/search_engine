import json

with open("index.json", "r") as file:
    index = json.load(file)

query = input("Search: ").lower()

if query in index:
    print("\nFound in: ")

    for document in index[query]:
        print("-", document)

else:
    print("No results found for:", query)