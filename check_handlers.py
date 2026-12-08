c = open('c:\\Users\\Sunil Kumar\\Downloads\\checklist new\\index.html', encoding='utf-8', errors='ignore').read()

# Find all occurrences of taskForm.onsubmit
import re
matches = list(re.finditer(r"taskForm['\"]\.onsubmit", c))
print(f"Found {len(matches)} occurrences of taskForm.onsubmit")
for m in matches:
    start = m.start()
    print(f"  Position {start}: ...{c[start:start+150]}...")

# Find saved to Supabase
idx = c.find('saved to Supabase')
print(f"\n'saved to Supabase' found at: {idx}")
if idx >= 0:
    print(f"Context: ...{c[idx-100:idx+100]}...")

# Find 'Assignment created' (old handler)
idx2 = c.find('Assignment created')
print(f"\n'Assignment created' found at: {idx2}")
if idx2 >= 0:
    print(f"Context: ...{c[idx2-100:idx2+100]}...")