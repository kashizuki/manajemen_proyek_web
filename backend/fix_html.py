"""Fix HTML files by removing dangling inline script content after the new static JS block."""

import os

base = r'c:\Users\Asus\Documents\tugas project management\flutter cadangan manajemen proyek\PROMANAGE\backend\api\templates'

def fix_projects_html():
    filepath = os.path.join(base, 'projects.html')
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # The marker we want to end at
    end_marker = "<script src=\"{% static 'js/projects.js' %}\"></script>\n{% endblock %}"
    idx = content.find(end_marker)
    if idx >= 0:
        new_content = content[:idx + len(end_marker)] + '\n'
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"projects.html fixed. New length: {len(new_content)} chars")
    else:
        print("Marker not found in projects.html")
        # Debug
        alt = content.find("projects.js")
        print(f"projects.js found at: {alt}")
        if alt >= 0:
            print(repr(content[alt-60:alt+60]))

fix_projects_html()
print("Done!")
