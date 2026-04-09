import sys
with open('e:/Shopping/frontend/app/globals.css', 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read().replace('\x00', '')
    
    # Simple check to remove corrupted lines if any at the end
    lines = content.split('\n')
    clean_lines = []
    for line in lines:
        if "■" in line or "\0" in line:
             continue
        clean_lines.append(line)

content = "\n".join(clean_lines)

if ".suggestionsList {" not in content:
    content += """
.suggestionsList {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  max-height: 200px;
  overflow-y: auto;
  z-index: 100;
  list-style: none;
  padding: 0;
  margin: 4px 0 0 0;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}
.suggestionsList li {
  padding: 8px 12px;
  cursor: pointer;
  border-bottom: 1px solid var(--border);
}
.suggestionsList li:last-child {
  border-bottom: none;
}
.suggestionsList li:hover {
  background: rgba(255, 255, 255, 0.05);
}
"""

with open('e:/Shopping/frontend/app/globals.css', 'w', encoding='utf-8') as f:
    f.write(content)
