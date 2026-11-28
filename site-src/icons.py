"""Inline-SVG-Icons und Strichzeichnungen (eigene Zeichnungen, currentColor)."""

def icon(name, cls=""):
    p = ICONS[name]
    c = f' class="i {cls}"' if cls else ' class="i"'
    return (f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>')

ICONS = {
    "arrow-right": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-down": '<path d="M12 5v14M6 13l6 6 6-6"/>',
    "arrow-left": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "list": '<rect x="4" y="3" width="16" height="18" rx="1"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    "users": '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14.2c2.8.3 5 2.6 5 5.8"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15.5" rx="1"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>',
    "check": '<path d="M5 12.5l4.2 4.2L19 7"/>',
    "x": '<path d="M6 6l12 12M18 6L6 18"/>',
    "half": '<circle cx="12" cy="12" r="8"/><path d="M12 4v16"/>',
    "play": '<path d="M7 4.5v15l12-7.5z" fill="currentColor"/>',
    "external": '<path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6"/>',
    "lock": '<rect x="5" y="10.5" width="14" height="10" rx="1"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>',
    "nocookie": '<circle cx="12" cy="12" r="8.5"/><path d="M6 6l12 12"/>',
    "archive": '<rect x="3" y="4" width="18" height="5" rx="1"/><path d="M5 9v11h14V9M10 13h4"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "scale": '<path d="M12 4v16M7 20h10M5 7h14M5 7l-3 7h6zM19 7l-3 7h6z"/>',
    "megaphone": '<path d="M4 10v4h3l7 4V6L7 10z"/><path d="M17.5 9a4 4 0 0 1 0 6"/>',
    "parliament": '<path d="M3 20h18M4 17h16M5 10h14M12 4l8 4H4z"/><path d="M7 10v7M10.3 10v7M13.7 10v7M17 10v7"/>',
    "quote": '<path d="M9 7H6a2 2 0 0 0-2 2v3h5v5H4M20 7h-3a2 2 0 0 0-2 2v3h5v5h-5"/>',
    "video": '<rect x="3" y="6" width="13" height="12" rx="1"/><path d="M16 10.5l5-3v9l-5-3"/>',
    "info": '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 8h.01"/>',
    "pie": '<path d="M12 3.5a8.5 8.5 0 1 0 8.5 8.5H12z"/><path d="M15 3.9A8.5 8.5 0 0 1 20.1 9H15z"/>',
    "github": '<path d="M9 19c-4 1.3-4-2-6-2.5M15 21v-3.5c0-1 .1-1.5-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12 12 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
}

S = 'stroke="#111" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
BLUE, RED, SOFT, WHITE, SHADOW = "#5cbfeb", "#e2564f", "#fbf8ee", "#ffffff", "#e3e3e3"

LOGO = f'''<svg viewBox="0 0 48 48" aria-hidden="true">
<circle cx="24" cy="24" r="22" fill="{WHITE}" stroke="#111" stroke-width="2.4"/>
<path d="M24 11v25M17 37h14" {S.replace('3"', '2.4"')}/>
<path d="M13 16h22" {S.replace('3"', '2.4"')}/>
<path d="M13 16l-4.5 10h9z" fill="{BLUE}" {S.replace('3"', '2.2"')}/>
<path d="M35 16l-4.5 10h9z" fill="{RED}" {S.replace('3"', '2.2"')}/>
<circle cx="24" cy="11" r="2" fill="#111"/>
</svg>'''

HERO = f'''<svg viewBox="0 0 420 330" role="img" aria-label="Zeichnung: Eine Waage. Links liegt das Gesetzbuch mit Paragrafenzeichen, rechts ein Geldsack. Die Waage neigt sich zum Gesetz.">
<ellipse cx="210" cy="306" rx="120" ry="10" fill="{SHADOW}"/>
<path d="M170 300h80l-10-26h-60z" fill="{WHITE}" {S}/>
<path d="M210 274V70" {S}/>
<circle cx="210" cy="60" r="12" fill="{WHITE}" {S}/>
<path d="M88 104L332 76" {S}/>
<circle cx="210" cy="90" r="5" fill="#111"/>
<!-- linke Schale (tiefer) -->
<path d="M88 104l-40 92M88 104l40 92" {S}/>
<path d="M36 196h104c-6 26-26 38-52 38s-46-12-52-38z" fill="{WHITE}" {S}/>
<rect x="56" y="150" width="64" height="46" rx="3" fill="{BLUE}" {S}/>
<path d="M66 160v26" {S}/>
<text x="92" y="186" text-anchor="middle" font-family="Montserrat, sans-serif" font-weight="700" font-size="30" fill="#111">§</text>
<!-- rechte Schale (höher) -->
<path d="M332 76l-40 92M332 76l40 92" {S}/>
<path d="M280 168h104c-6 26-26 38-52 38s-46-12-52-38z" fill="{WHITE}" {S}/>
<path d="M314 132c-14 6-20 18-20 26 0 7 6 10 14 10h48c8 0 14-3 14-10 0-8-6-20-20-26" fill="{RED}" {S}/>
<path d="M318 132l-6-12h40l-6 12z" fill="{RED}" {S}/>
<path d="M316 132h32" {S}/>
<text x="332" y="160" text-anchor="middle" font-family="Montserrat, sans-serif" font-weight="700" font-size="20" fill="#111">€</text>
<!-- Sprechblasen -->
<rect x="150" y="8" width="44" height="30" rx="6" fill="{WHITE}" {S}/>
<path d="M160 38l-4 10 12-10" fill="{WHITE}" {S}/>
<path d="M164 23h0M172 23h0M180 23h0" stroke="#111" stroke-width="5" stroke-linecap="round"/>
<rect x="228" y="14" width="44" height="30" rx="6" fill="{WHITE}" {S}/>
<path d="M260 44l4 10-12-10" fill="{WHITE}" {S}/>
<path d="M250 22v9M250 37h0" stroke="#111" stroke-width="4" stroke-linecap="round"/>
</svg>'''

# Strichzeichnungen für die fünf Themen
THEME_ART = {
    1: f'''<svg viewBox="0 0 160 120" aria-hidden="true">
<ellipse cx="80" cy="112" rx="40" ry="5" fill="{SHADOW}"/>
<circle cx="80" cy="30" r="18" fill="{WHITE}" {S}/>
<circle cx="74" cy="27" r="2" fill="#111"/><circle cx="86" cy="27" r="2" fill="#111"/>
<path d="M73 35c4 4 10 4 14 0" {S}/>
<rect x="60" y="50" width="40" height="48" rx="12" fill="{WHITE}" {S}/>
<path d="M80 52l-5 6 5 26 5-26z" fill="{BLUE}" {S.replace('3"','2.4"')}/>
<path d="M66 98v10h8M94 98v10h-8" {S}/>
<path d="M60 62c-12-6-16-20-14-30" {S}/>
<path d="M46 32l-4-8M46 32l2-9M46 32l6-6" {S.replace('3"','2.4"')}/>
<path d="M100 64c10 0 14 4 18 10" {S}/>
<rect x="110" y="70" width="24" height="30" rx="2" fill="{RED}" {S}/>
<path d="M116 80h12M116 87h12M116 94h7" {S.replace('3"','2.2"')}/>
</svg>''',
    2: f'''<svg viewBox="0 0 160 120" aria-hidden="true">
<ellipse cx="80" cy="112" rx="58" ry="5" fill="{SHADOW}"/>
<path d="M30 42L80 14l50 28z" fill="{BLUE}" {S}/>
<rect x="30" y="42" width="100" height="10" fill="{WHITE}" {S}/>
<path d="M42 52v42M62 52v42M98 52v42M118 52v42" {S}/>
<rect x="74" y="66" width="12" height="28" fill="{RED}" {S}/>
<rect x="24" y="94" width="112" height="12" fill="{WHITE}" {S}/>
<text x="80" y="38" text-anchor="middle" font-family="Montserrat, sans-serif" font-weight="700" font-size="14" fill="#111">§</text>
</svg>''',
    3: f'''<svg viewBox="0 0 160 120" aria-hidden="true">
<ellipse cx="80" cy="112" rx="38" ry="5" fill="{SHADOW}"/>
<path d="M62 106h36l-5-12H67z" fill="{WHITE}" {S}/>
<path d="M80 94V24" {S}/>
<circle cx="80" cy="20" r="6" fill="{WHITE}" {S}/>
<path d="M36 34h88" {S}/>
<path d="M36 34l-14 32M36 34l14 32M124 34l-14 32M124 34l14 32" {S}/>
<path d="M18 66h36c-2 10-9 15-18 15s-16-5-18-15z" fill="{BLUE}" {S}/>
<path d="M106 66h36c-2 10-9 15-18 15s-16-5-18-15z" fill="{RED}" {S}/>
</svg>''',
    4: f'''<svg viewBox="0 0 160 120" aria-hidden="true">
<ellipse cx="80" cy="112" rx="46" ry="5" fill="{SHADOW}"/>
<path d="M44 10h52l18 18v76H44z" fill="{WHITE}" {S}/>
<path d="M96 10v18h18" fill="none" {S}/>
<path d="M56 40h40M56 52h44M56 64h30M56 76h22" {S.replace('3"','2.4"')}/>
<circle cx="102" cy="78" r="18" fill="{BLUE}" fill-opacity=".55" {S}/>
<path d="M115 91l16 16" stroke="#111" stroke-width="6" stroke-linecap="round"/>
<path d="M94 78h16M102 70v16" stroke="{RED}" stroke-width="0"/>
<text x="102" y="85" text-anchor="middle" font-family="Montserrat, sans-serif" font-weight="700" font-size="18" fill="#111">€</text>
</svg>''',
    5: f'''<svg viewBox="0 0 160 120" aria-hidden="true">
<ellipse cx="80" cy="112" rx="56" ry="5" fill="{SHADOW}"/>
<path d="M34 18h88v78a8 8 0 0 1-8 8H30a8 8 0 0 1-8-8V40h12" fill="{WHITE}" {S}/>
<path d="M22 40v56a6 6 0 0 0 12 0V18" fill="none" {S}/>
<rect x="46" y="30" width="62" height="12" fill="{BLUE}" {S}/>
<rect x="46" y="52" width="26" height="22" fill="{RED}" {S}/>
<path d="M80 54h28M80 62h28M80 70h20M46 84h62M46 92h44" {S.replace('3"','2.4"')}/>
</svg>''',
}

ALL_ART = f'''<svg viewBox="0 0 160 120" aria-hidden="true">
<circle cx="80" cy="56" r="40" fill="{BLUE}" stroke="#111" stroke-width="2.4"/>
<text x="80" y="68" text-anchor="middle" font-family="Montserrat, sans-serif" font-weight="700" font-size="34" fill="#111">72</text>
</svg>'''
