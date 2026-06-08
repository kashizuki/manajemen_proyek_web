"""
Script untuk memisahkan JavaScript inline dari HTML templates Django
ke file .js terpisah di static/js/
"""
import re
import os

BASE_TEMPLATES = r'api/templates'
STATIC_JS = r'api/static/js'

os.makedirs(STATIC_JS, exist_ok=True)

# Map: html_file -> js_output_file
CONFIG = {
    'base.html':                   'base.js',
    'home.html':                   'home.js',
    'projects.html':               'projects.js',
    'project_detail.html':         'project_detail.js',
    'work_detail.html':            'work_detail.js',
    'profile.html':                'profile.js',
    'task_report.html':            'task_report.js',
    'components/header.html':      'header.js',
    'components/login_modal.html': 'login_modal.js',
}

INLINE_SCRIPT_RE = re.compile(
    r'<script(?![^>]*\bsrc\b)[^>]*>(.*?)</script>',
    re.DOTALL
)

for html_name, js_name in CONFIG.items():
    html_path = os.path.join(BASE_TEMPLATES, html_name)
    js_path   = os.path.join(STATIC_JS, js_name)

    with open(html_path, encoding='utf-8') as fh:
        content = fh.read()

    matches = list(INLINE_SCRIPT_RE.finditer(content))
    if not matches:
        print(f'[SKIP] No inline scripts in {html_name}')
        continue

    # --- Write all JS to the .js file ---
    js_parts = [m.group(1).strip() for m in matches if m.group(1).strip()]
    with open(js_path, 'w', encoding='utf-8') as fh:
        fh.write('\n\n'.join(js_parts) + '\n')

    # --- Remove all inline <script> blocks from HTML, keeping whitespace clean ---
    # Work backwards so indices stay valid
    new_content = content
    for m in reversed(matches):
        new_content = new_content[:m.start()] + new_content[m.end():]

    # --- Insert the external <script src="..."> reference ---
    # base.html is special: its scripts go inside {% block extra_js %}{% endblock %}
    # For every other file, add it just before {% endblock %} of the extra_js block
    # or at the very end if not found.
    
    script_tag = f"{{% load static %}}\n<script src=\"{{% static 'js/{js_name}' %}}\"></script>"

    # Place the tag at the position where the last script was removed
    # We recorded the last match start before we modified content.
    last_start = matches[-1].start()

    # Adjust: the length of earlier removals changes the offset.
    # Easier: just append to the {% block extra_js %} section.
    # Strategy: insert just before the LAST {% endblock %} in the file.
    last_endblock = new_content.rfind('{%')
    # Find last "{% endblock %}" 
    endblock_re = re.compile(r'\{%\s*endblock\s*%\}')
    endblock_matches = list(endblock_re.finditer(new_content))

    if endblock_matches:
        insert_pos = endblock_matches[-1].start()
        new_content = (
            new_content[:insert_pos]
            + script_tag + '\n'
            + new_content[insert_pos:]
        )
    else:
        # fallback: append at end
        new_content = new_content.rstrip() + '\n' + script_tag + '\n'

    with open(html_path, 'w', encoding='utf-8') as fh:
        fh.write(new_content)

    print(f'[OK] {html_name} -> {js_name}  ({len(js_parts)} block(s), {sum(len(p) for p in js_parts)} chars)')

print('\nSelesai.')
