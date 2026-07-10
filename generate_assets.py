"""
generate_assets.py
Generates SVG-based equipment symbol images for ChemPilot PFD nodes.
Run once to populate the assets folder.
"""

import os

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

SVG_ASSETS = {
    "furnace.svg": """<svg xmlns="http://www.w3.org/2000/svg" width="120" height="100" viewBox="0 0 120 100">
  <rect x="10" y="15" width="100" height="70" rx="5" fill="#2d2d2d" stroke="#ff6b35" stroke-width="3"/>
  <rect x="20" y="25" width="80" height="50" rx="3" fill="#1a1a1a"/>
  <ellipse cx="60" cy="50" rx="25" ry="20" fill="#ff4500" opacity="0.8"/>
  <ellipse cx="60" cy="50" rx="15" ry="12" fill="#ff8c00" opacity="0.9"/>
  <ellipse cx="60" cy="50" rx="7" ry="6" fill="#ffd700"/>
  <line x1="40" y1="72" x2="50" y2="55" stroke="#ff6b35" stroke-width="2"/>
  <line x1="60" y1="72" x2="60" y2="52" stroke="#ff8c00" stroke-width="2"/>
  <line x1="80" y1="72" x2="70" y2="55" stroke="#ff6b35" stroke-width="2"/>
  <rect x="50" y="85" width="20" height="8" fill="#555" rx="2"/>
  <text x="60" y="10" text-anchor="middle" font-family="Arial" font-size="9" fill="#ff6b35" font-weight="bold">FURNACE</text>
</svg>""",

    "reactor.svg": """<svg xmlns="http://www.w3.org/2000/svg" width="100" height="120" viewBox="0 0 100 120">
  <ellipse cx="50" cy="25" rx="35" ry="12" fill="#1e3a5f" stroke="#4fc3f7" stroke-width="2.5"/>
  <rect x="15" y="25" width="70" height="70" fill="#1e3a5f" stroke="#4fc3f7" stroke-width="2.5"/>
  <ellipse cx="50" cy="95" rx="35" ry="12" fill="#1e3a5f" stroke="#4fc3f7" stroke-width="2.5"/>
  <line x1="28" y1="45" x2="72" y2="45" stroke="#4fc3f7" stroke-width="1.5" stroke-dasharray="4,3"/>
  <line x1="28" y1="60" x2="72" y2="60" stroke="#4fc3f7" stroke-width="1.5" stroke-dasharray="4,3"/>
  <line x1="28" y1="75" x2="72" y2="75" stroke="#4fc3f7" stroke-width="1.5" stroke-dasharray="4,3"/>
  <circle cx="50" cy="15" r="5" fill="#4fc3f7"/>
  <line x1="50" y1="10" x2="50" y2="0" stroke="#4fc3f7" stroke-width="2.5"/>
  <circle cx="50" cy="105" r="5" fill="#4fc3f7"/>
  <line x1="50" y1="110" x2="50" y2="120" stroke="#4fc3f7" stroke-width="2.5"/>
  <text x="50" y="60" text-anchor="middle" font-family="Arial" font-size="8" fill="#4fc3f7" font-weight="bold">R</text>
</svg>""",

    "separator.svg": """<svg xmlns="http://www.w3.org/2000/svg" width="140" height="90" viewBox="0 0 140 90">
  <ellipse cx="20" cy="45" rx="12" ry="30" fill="#1a3a2a" stroke="#26a69a" stroke-width="2.5"/>
  <rect x="20" y="15" width="100" height="60" fill="#1a3a2a" stroke="#26a69a" stroke-width="2.5"/>
  <ellipse cx="120" cy="45" rx="12" ry="30" fill="#1a3a2a" stroke="#26a69a" stroke-width="2.5"/>
  <line x1="20" y1="55" x2="120" y2="55" stroke="#26a69a" stroke-width="1.5" stroke-dasharray="5,3"/>
  <rect x="20" y="55" width="100" height="20" fill="#0d4d40" opacity="0.7"/>
  <line x1="0" y1="45" x2="20" y2="45" stroke="#26a69a" stroke-width="2.5" marker-end="url(#arr)"/>
  <line x1="120" y1="25" x2="140" y2="10" stroke="#26a69a" stroke-width="2.5"/>
  <line x1="120" y1="65" x2="140" y2="80" stroke="#26a69a" stroke-width="2.5"/>
  <text x="70" y="40" text-anchor="middle" font-family="Arial" font-size="8" fill="#26a69a" font-weight="bold">SEP</text>
  <text x="145" y="12" font-family="Arial" font-size="7" fill="#80cbc4">GAS</text>
  <text x="145" y="82" font-family="Arial" font-size="7" fill="#80cbc4">LIQ</text>
</svg>""",

    "distillation_column.svg": """<svg xmlns="http://www.w3.org/2000/svg" width="90" height="160" viewBox="0 0 90 160">
  <ellipse cx="45" cy="20" rx="30" ry="10" fill="#2a1a4a" stroke="#ab47bc" stroke-width="2.5"/>
  <rect x="15" y="20" width="60" height="120" fill="#2a1a4a" stroke="#ab47bc" stroke-width="2.5"/>
  <ellipse cx="45" cy="140" rx="30" ry="10" fill="#2a1a4a" stroke="#ab47bc" stroke-width="2.5"/>
  <line x1="20" y1="50" x2="70" y2="50" stroke="#ab47bc" stroke-width="1.5"/>
  <line x1="20" y1="70" x2="70" y2="70" stroke="#ab47bc" stroke-width="1.5"/>
  <line x1="20" y1="90" x2="70" y2="90" stroke="#ab47bc" stroke-width="1.5"/>
  <line x1="20" y1="110" x2="70" y2="110" stroke="#ab47bc" stroke-width="1.5"/>
  <circle cx="35" cy="50" r="4" fill="#ab47bc"/>
  <circle cx="55" cy="70" r="4" fill="#ab47bc"/>
  <circle cx="35" cy="90" r="4" fill="#ab47bc"/>
  <circle cx="55" cy="110" r="4" fill="#ab47bc"/>
  <line x1="45" y1="10" x2="45" y2="0" stroke="#ab47bc" stroke-width="2.5"/>
  <line x1="45" y1="150" x2="45" y2="160" stroke="#ab47bc" stroke-width="2.5"/>
  <line x1="75" y1="90" x2="90" y2="90" stroke="#ab47bc" stroke-width="2.5"/>
  <text x="45" y="82" text-anchor="middle" font-family="Arial" font-size="7" fill="#ab47bc" font-weight="bold">DC</text>
</svg>""",

    "heat_exchanger.svg": """<svg xmlns="http://www.w3.org/2000/svg" width="140" height="80" viewBox="0 0 140 80">
  <ellipse cx="20" cy="40" rx="12" ry="25" fill="#1a2a3a" stroke="#f57c00" stroke-width="2.5"/>
  <rect x="20" y="15" width="100" height="50" fill="#1a2a3a" stroke="#f57c00" stroke-width="2.5"/>
  <ellipse cx="120" cy="40" rx="12" ry="25" fill="#1a2a3a" stroke="#f57c00" stroke-width="2.5"/>
  <line x1="35" y1="15" x2="35" y2="65" stroke="#f57c00" stroke-width="1.5"/>
  <line x1="50" y1="15" x2="50" y2="65" stroke="#ff8f00" stroke-width="1.5"/>
  <line x1="65" y1="15" x2="65" y2="65" stroke="#f57c00" stroke-width="1.5"/>
  <line x1="80" y1="15" x2="80" y2="65" stroke="#ff8f00" stroke-width="1.5"/>
  <line x1="95" y1="15" x2="95" y2="65" stroke="#f57c00" stroke-width="1.5"/>
  <line x1="110" y1="15" x2="110" y2="65" stroke="#ff8f00" stroke-width="1.5"/>
  <line x1="0" y1="40" x2="20" y2="40" stroke="#f57c00" stroke-width="2.5"/>
  <line x1="120" y1="40" x2="140" y2="40" stroke="#f57c00" stroke-width="2.5"/>
  <line x1="70" y1="0" x2="70" y2="15" stroke="#ff8f00" stroke-width="2.5"/>
  <line x1="70" y1="65" x2="70" y2="80" stroke="#ff8f00" stroke-width="2.5"/>
  <text x="70" y="43" text-anchor="middle" font-family="Arial" font-size="7" fill="#ffb74d" font-weight="bold">HX</text>
</svg>""",

    "pump.svg": """<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">
  <circle cx="50" cy="50" r="35" fill="#1a2a1a" stroke="#66bb6a" stroke-width="3"/>
  <circle cx="50" cy="50" r="20" fill="#0d1f0d" stroke="#66bb6a" stroke-width="2"/>
  <path d="M50 30 L65 50 L50 45 Z" fill="#66bb6a"/>
  <path d="M50 30 L35 50 L50 45 Z" fill="#388e3c"/>
  <line x1="85" y1="50" x2="100" y2="50" stroke="#66bb6a" stroke-width="3"/>
  <line x1="0" y1="50" x2="15" y2="50" stroke="#66bb6a" stroke-width="3"/>
  <rect x="45" y="85" width="10" height="15" fill="#555" rx="2"/>
  <text x="50" y="55" text-anchor="middle" font-family="Arial" font-size="9" fill="#66bb6a" font-weight="bold">P</text>
</svg>""",

    "compressor.svg": """<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">
  <circle cx="50" cy="50" r="38" fill="#1a1a2e" stroke="#5c6bc0" stroke-width="3"/>
  <circle cx="50" cy="50" r="25" fill="#0d0d1f" stroke="#5c6bc0" stroke-width="2"/>
  <path d="M50 25 L65 45 L50 40 Z" fill="#5c6bc0"/>
  <path d="M75 65 L55 55 L60 50 Z" fill="#5c6bc0"/>
  <path d="M25 65 L45 55 L40 50 Z" fill="#3949ab"/>
  <path d="M50 25 L35 45 L50 40 Z" fill="#3949ab"/>
  <circle cx="50" cy="50" r="8" fill="#5c6bc0"/>
  <line x1="88" y1="50" x2="100" y2="50" stroke="#5c6bc0" stroke-width="3"/>
  <line x1="0" y1="50" x2="12" y2="50" stroke="#5c6bc0" stroke-width="3"/>
  <text x="50" y="55" text-anchor="middle" font-family="Arial" font-size="8" fill="#7986cb" font-weight="bold">C</text>
</svg>"""
}

for filename, content in SVG_ASSETS.items():
    filepath = os.path.join(ASSETS_DIR, filename)
    with open(filepath, "w") as f:
        f.write(content)
    print(f"Created: {filepath}")

print("\nAll assets generated successfully.")
