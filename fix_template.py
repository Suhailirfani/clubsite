import os

# Read the file
filepath = r'd:\work\clubapp\clubsite\templates\clubhome\apply.html'
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# Count occurrences before
before_count = content.count('blood=="')

# Replace all occurrences
content = content.replace('blood=="', 'blood == "')

# Count occurrences after
after_count = content.count('blood == "')

# Write back
with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print(f"Replaced {before_count} occurrences")
print(f"Now has {after_count} correct instances")
print("File updated successfully!")
