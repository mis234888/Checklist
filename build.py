import os

# Read the backup HTML
with open('index_backup.html', 'r', encoding='utf-8') as f:
    html = f.read()

# The JavaScript is too large for editor - we'll write app.js separately
# Update HTML to load app.js instead of inline script
html = html.replace(
    '<script src="supabase-config.js"></script>',
    '<script src="supabase-config.js"></script>\n<script src="app.js"></script>'
)

# Remove the old inline script (everything between <script> and </script> at the end)
import re
html = re.sub(r'<script>[\s\S]*</script>\s*</body>', '<script src="app.js"></script></body>', html)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('index.html updated to load app.js')
print('Size:', len(html))