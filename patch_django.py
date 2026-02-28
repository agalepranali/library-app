"""
Patch for Django 4.2 + Python 3.14 compatibility issue.
Fixes 'super' object has no attribute 'dicts' error in template context.
"""
import os
import sys

# Path to Django's context.py
django_path = os.path.join(
    os.path.dirname(__file__),
    ".venv", "Lib", "site-packages", "django", "template", "context.py"
)

if not os.path.exists(django_path):
    print(f"❌ Django context.py not found at {django_path}")
    sys.exit(1)

# Read the file
with open(django_path, 'r', encoding='utf-8') as f:
    content = f.read()

# The problematic code in __copy__ method tries to access self.dicts
# We need to replace it with a simpler, compatible version
old_code = '''    def __copy__(self):
        duplicate = copy(self.__class__.__bases__[0])
        duplicate.dicts = self.dicts
        return duplicate'''

new_code = '''    def __copy__(self):
        duplicate = self.__class__.__bases__[0]()
        duplicate.dicts = list(self.dicts)
        return duplicate'''

if old_code in content:
    content = content.replace(old_code, new_code)
    with open(django_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ Django context.py patched successfully!")
else:
    # Try alternative approach - look for the __copy__ method and patch it differently
    if 'def __copy__(self):' in content:
        # More surgical fix - just ensure we're not calling copy() on the parent class
        lines = content.split('\n')
        new_lines = []
        i = 0
        while i < len(lines):
            if 'def __copy__(self):' in lines[i]:
                # Found the method, replace the next few lines
                new_lines.append(lines[i])  # def __copy__(self):
                i += 1
                indent = '        '
                # Skip the old implementation
                while i < len(lines) and (lines[i].startswith(indent + ' ') or lines[i].strip() == ''):
                    if 'return duplicate' in lines[i]:
                        i += 1
                        break
                    i += 1
                # Add new implementation
                new_lines.append(f'{indent}duplicate = self.__class__.__bases__[0]()')
                new_lines.append(f'{indent}duplicate.dicts = list(self.dicts)')
                new_lines.append(f'{indent}return duplicate')
            else:
                new_lines.append(lines[i])
                i += 1
        
        with open(django_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(new_lines))
        print("✅ Django context.py patched successfully (alternative method)!")
    else:
        print("⚠️  Could not find the problematic code pattern. Manual patch may be needed.")
