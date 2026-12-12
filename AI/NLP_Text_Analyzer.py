import re
from collections import Counter

print("===== NLP Text Analyzer =====")

text = input("Enter your text: ")

clean_text = re.sub(r'[^\w\s]', '', text)

words = clean_text.split()

word_count = len(words)
character_count = len(text)

frequency = Counter(words)

print("\n===== Analysis Results =====")
print("Original Text:", text)
print("Clean Text:", clean_text)
print("Number of Words:", word_count)
print("Number of Characters:", character_count)
print("Tokens:", words)

print("\nWord Frequency:")
for word, count in frequency.most_common():
    print(word, ":", count)

if frequency:
    print("\nMost Frequent Word:", frequency.most_common(1)[0][0])
else:
    print("\nNo words found.")