import re

filepath = r'c:\Users\Asus\Documents\tugas project management\flutter cadangan manajemen proyek\PROMANAGE\backend\api\templates\projects.html'
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# Find end of the new static js block
marker_text = "<script src=\"{% static 'js/projects.js' %}\"></script>\n{% endblock %}"
idx = content.find(marker_text)
if idx >= 0:
    end_pos = idx + len(marker_text)
    # Keep only up to and including this endblock
    new_content = content[:end_pos] + '\n'
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print(f"Done! Truncated at position {end_pos}. New length: {len(new_content)}")
else:
    print("Marker not found!")
    print("Searching for static js...")
    static_idx = content.find("js/projects.js")
    print(f"projects.js found at: {static_idx}")
    print(repr(content[static_idx-30:static_idx+80]))
