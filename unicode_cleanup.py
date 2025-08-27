#!/usr/bin/env python3
"""
Unicode Character Cleanup Script

This script removes Unicode characters and emojis from specified file types in the current 
directory and subdirectories, replacing them with ASCII equivalents or removing them entirely.

Specifically designed to fix Windows console encoding issues with 'charmap' codec errors.

Usage:
    python unicode_cleanup.py                    # Process default file types
    python unicode_cleanup.py .py .txt .md      # Process only specified extensions
    python unicode_cleanup.py --all             # Process all text-like files
"""

import os
import re
import sys
import argparse
from pathlib import Path

# Comprehensive mapping of Unicode characters to ASCII replacements
UNICODE_REPLACEMENTS = {
    # Arrows
    '\u2192': ' -> ',      # → (right arrow)
    '\u2190': ' <- ',      # ← (left arrow) 
    '\u2191': ' ^ ',       # ↑ (up arrow)
    '\u2193': ' v ',       # ↓ (down arrow)
    '\u21d2': ' => ',      # ⇒ (double right arrow)
    '\u21d0': ' <= ',      # ⇐ (double left arrow)
    
    # Checkmarks and X marks
    '\u2713': '[DONE]',    # ✓ (check mark)
    '\u2714': '[DONE]',    # ✔ (heavy check mark)  
    '\u2705': '[SUCCESS]', # ✅ (white heavy check mark)
    '\u274c': '[ERROR]',   # ❌ (cross mark)
    '\u2717': '[X]',       # ✗ (ballot x)
    '\u2718': '[X]',       # ✘ (heavy ballot x)
    
    # Bullets and list markers
    '\u2022': '- ',        # • (bullet)
    '\u25e6': '- ',        # ◦ (white bullet)
    '\u2023': '- ',        # ‣ (triangular bullet)
    '\u25aa': '- ',        # ▪ (black small square)
    '\u25ab': '- ',        # ▫ (white small square)
    
    # Emojis - Faces and people
    '\U0001f600': '[SMILE]',     # 😀 grinning face
    '\U0001f601': '[GRIN]',      # 😁 beaming face
    '\U0001f602': '[LAUGH]',     # 😂 face with tears of joy
    '\U0001f44d': '[THUMBS_UP]', # 👍 thumbs up
    '\U0001f44e': '[THUMBS_DOWN]', # 👎 thumbs down
    '\U0001f645': '[NO]',        # 🙅 person gesturing no
    '\U0001f646': '[OK]',        # 🙆 person gesturing OK
    
    # Emojis - Objects and symbols
    '\U0001f680': '[ROCKET]',    # 🚀 rocket
    '\U0001f50d': '[SEARCH]',    # 🔍 magnifying glass
    '\U0001f4c8': '[CHART]',     # 📈 chart increasing
    '\U0001f4c9': '[CHART_DOWN]', # 📉 chart decreasing  
    '\U0001f4ca': '[BAR_CHART]', # 📊 bar chart
    '\U0001f4cb': '[CLIPBOARD]', # 📋 clipboard
    '\U0001f4cc': '[PIN]',       # 📌 pushpin
    '\U0001f4cd': '[LOCATION]',  # 📍 round pushpin
    '\U0001f4ce': '[PAPERCLIP]', # 📎 paperclip
    '\U0001f4d1': '[BOOKMARK]',  # 📑 bookmark tabs
    '\U0001f4d2': '[LEDGER]',    # 📒 ledger
    '\U0001f4d6': '[BOOK]',      # 📖 open book
    '\U0001f4dd': '[MEMO]',      # 📝 memo
    '\U0001f4e1': '[SATELLITE]', # 📡 satellite antenna
    '\U0001f4f1': '[MOBILE]',    # 📱 mobile phone
    '\U0001f4f2': '[LAPTOP]',    # 📲 mobile phone with arrow
    '\U0001f4be': '[FLOPPY]',    # 💾 floppy disk
    '\U0001f4bf': '[DVD]',       # 💿 optical disk
    '\U0001f4c2': '[FOLDER]',    # 📂 open file folder
    '\U0001f5c2': '[CARD_INDEX]', # 🗂 card index dividers
    
    # Emojis - Warning and info
    '\U0001f6a8': '[ALARM]',     # 🚨 police car light
    '\U0001f6ab': '[PROHIBITED]', # 🚫 prohibited
    '\U0001f6ad': '[NO_SMOKING]', # 🚭 no smoking
    '\U0001f525': '[FIRE]',      # 🔥 fire
    '\U0001f4a5': '[COLLISION]', # 💥 collision
    '\U0001f4a1': '[IDEA]',      # 💡 light bulb
    '\u2139\ufe0f': '[INFO]',    # ℹ️ information
    '\u2139': '[INFO]',          # ℹ information
    '\u26a0\ufe0f': '[WARNING]', # ⚠️ warning
    '\u26a0': '[WARNING]',       # ⚠ warning
    '\u23f9\ufe0f': '[STOP]',    # ⏹️ stop button
    '\u23f9': '[STOP]',          # ⏹ stop button
    '\u23f1\ufe0f': '[TIMER]',   # ⏱️ stopwatch  
    '\u23f1': '[TIMER]',         # ⏱ stopwatch
    
    # Emojis - Communication
    '\U0001f4ac': '[SPEECH]',    # 💬 speech balloon
    '\U0001f4ad': '[THOUGHT]',   # 💭 thought balloon
    '\U0001f4e2': '[LOUDSPEAKER]', # 📢 loudspeaker
    '\U0001f4e3': '[MEGAPHONE]', # 📣 megaphone
    '\U0001f4e7': '[EMAIL]',     # 📧 e-mail
    '\U0001f4e8': '[INBOX]',     # 📨 incoming envelope
    '\U0001f4e9': '[OUTBOX]',    # 📩 envelope with arrow
    '\U0001f514': '[BELL]',      # 🔔 bell
    '\U0001f515': '[BELL_OFF]',  # 🔕 bell with slash
    '\U0001f4de': '[PHONE]',     # 📞 telephone receiver
    '\U0001f4df': '[PAGER]',     # 📟 pager
    '\U0001f4e0': '[FAX]',       # 📠 fax machine
    
    # Emojis - Hands and gestures  
    '\U0001f91d': '[HANDSHAKE]', # 🤝 handshake
    '\U0001f44f': '[CLAP]',      # 👏 clapping hands
    '\U0001f64f': '[PRAY]',      # 🙏 folded hands
    '\u270b': '[HAND]',          # ✋ raised hand
    '\u270a': '[FIST]',          # ✊ raised fist
    '\u270c\ufe0f': '[PEACE]',   # ✌️ victory hand
    '\u270c': '[PEACE]',         # ✌ victory hand
    '\U0001f448': '[LEFT]',      # 👈 backhand index pointing left
    '\U0001f449': '[RIGHT]',     # 👉 backhand index pointing right
    '\U0001f446': '[UP]',        # 👆 backhand index pointing up
    '\U0001f447': '[DOWN]',      # 👇 backhand index pointing down
    
    # Emojis - Activities and sports
    '\u26bd': '[SOCCER]',        # ⚽ soccer ball
    '\u26be': '[BASEBALL]',      # ⚾ baseball
    '\U0001f3c0': '[BASKETBALL]', # 🏀 basketball
    '\U0001f3c8': '[FOOTBALL]',  # 🏈 american football
    '\U0001f3be': '[TENNIS]',    # 🎾 tennis
    '\U0001f3c9': '[RUGBY]',     # 🏉 rugby football
    '\U0001f3af': '[DART]',      # 🎯 direct hit
    '\U0001f3b2': '[DICE]',      # 🎲 game die
    '\U0001f3b4': '[CARDS]',     # 🎴 flower playing cards
    
    # Time and calendar
    '\U0001f551': '[TIME]',      # 🕑 two o'clock
    '\U0001f552': '[TIME]',      # 🕒 three o'clock
    '\U0001f553': '[TIME]',      # 🕓 four o'clock
    '\U0001f554': '[TIME]',      # 🕔 five o'clock
    '\U0001f555': '[TIME]',      # 🕕 six o'clock
    '\U0001f556': '[TIME]',      # 🕖 seven o'clock
    '\U0001f557': '[TIME]',      # 🕗 eight o'clock
    '\U0001f558': '[TIME]',      # 🕘 nine o'clock
    '\U0001f559': '[TIME]',      # 🕙 ten o'clock
    '\U0001f55a': '[TIME]',      # 🕚 eleven o'clock
    '\U0001f55b': '[TIME]',      # 🕛 twelve o'clock
    '\U0001f4c5': '[CALENDAR]',  # 📅 calendar
    '\U0001f4c6': '[DATE]',      # 📆 tear-off calendar
    
    # Transport and places
    '\U0001f697': '[CAR]',       # 🚗 automobile
    '\U0001f695': '[TAXI]',      # 🚕 taxi
    '\U0001f68c': '[BUS]',       # 🚌 bus
    '\U0001f68d': '[BUS_STOP]',  # 🚍 oncoming bus
    '\U0001f681': '[HELICOPTER]', # 🚁 helicopter
    '\U0001f6e9\ufe0f': '[PLANE]', # 🛩️ small airplane
    '\U0001f6e9': '[PLANE]',     # 🛩 small airplane
    '\u2708\ufe0f': '[AIRPLANE]', # ✈️ airplane  
    '\u2708': '[AIRPLANE]',      # ✈ airplane
    '\U0001f3e0': '[HOUSE]',     # 🏠 house
    '\U0001f3e2': '[OFFICE]',    # 🏢 office building
    '\U0001f3e6': '[BANK]',      # 🏦 bank
    '\U0001f3e8': '[HOSPITAL]',  # 🏨 hotel
    '\U0001f3ea': '[STORE]',     # 🏪 convenience store
    '\U0001f3eb': '[SCHOOL]',    # 🏫 school
    '\U0001f3ec': '[DEPARTMENT]', # 🏬 department store
    '\U0001f3ed': '[FACTORY]',   # 🏭 factory
    
    # Weather and nature
    '\u2600\ufe0f': '[SUN]',     # ☀️ sun
    '\u2600': '[SUN]',           # ☀ sun  
    '\u2601\ufe0f': '[CLOUD]',   # ☁️ cloud
    '\u2601': '[CLOUD]',         # ☁ cloud
    '\u26c5': '[PARTLY_CLOUDY]', # ⛅ sun behind cloud
    '\u2614': '[UMBRELLA]',      # ☔ umbrella with rain drops
    '\u26a1': '[LIGHTNING]',     # ⚡ high voltage
    '\u2744\ufe0f': '[SNOWFLAKE]', # ❄️ snowflake
    '\u2744': '[SNOWFLAKE]',     # ❄ snowflake
    '\U0001f325\ufe0f': '[SUN_CLOUD]', # 🌥️ sun behind large cloud
    '\U0001f325': '[SUN_CLOUD]', # 🌥 sun behind large cloud
    '\U0001f326\ufe0f': '[SUN_RAIN]', # 🌦️ sun behind rain cloud  
    '\U0001f326': '[SUN_RAIN]',  # 🌦 sun behind rain cloud
    '\U0001f327\ufe0f': '[CLOUD_RAIN]', # 🌧️ cloud with rain
    '\U0001f327': '[CLOUD_RAIN]', # 🌧 cloud with rain
    '\U0001f328\ufe0f': '[CLOUD_SNOW]', # 🌨️ cloud with snow
    '\U0001f328': '[CLOUD_SNOW]', # 🌨 cloud with snow
    '\U0001f329\ufe0f': '[LIGHTNING]', # 🌩️ cloud with lightning
    '\U0001f329': '[LIGHTNING]',  # 🌩 cloud with lightning
    
    # Links and references  
    '\U0001f517': '[LINK]',      # 🔗 link
    '\U0001f4ce': '[CLIP]',      # 📎 paperclip
    '\U0001f587\ufe0f': '[LINK_2]', # 🖇️ linked paperclips
    '\U0001f587': '[LINK_2]',    # 🖇 linked paperclips
    
    # People and professions
    '\U0001f465': '[PEOPLE]',    # 👥 busts in silhouette  
    '\U0001f466': '[BOY]',       # 👦 boy
    '\U0001f467': '[GIRL]',      # 👧 girl
    '\U0001f468': '[MAN]',       # 👨 man
    '\U0001f469': '[WOMAN]',     # 👩 woman
    '\U0001f474': '[OLD_MAN]',   # 👴 old man
    '\U0001f475': '[OLD_WOMAN]', # 👵 old woman
    '\U0001f476': '[BABY]',      # 👶 baby
    '\U0001f477': '[CONSTRUCTION]', # 👷 construction worker
    '\U0001f478': '[PRINCESS]',  # 👸 princess
    '\U0001f482': '[GUARD]',     # 💂 guard
    '\U0001f46e': '[POLICE]',    # 👮 police officer
    '\U0001f473': '[TURBAN]',    # 👳 person wearing turban
    '\U0001f472': '[MAN_HAT]',   # 👲 man with chinese cap
    '\U0001f471': '[BLOND]',     # 👱 person: blond hair
    '\U0001f470': '[BRIDE]',     # 👰 person with veil
    '\U0001f64d': '[FROWN]',     # 🙍 person frowning
    '\U0001f64e': '[POUTING]',   # 🙎 person pouting
    '\U0001f645': '[NO_GESTURE]', # 🙅 person gesturing no
    '\U0001f646': '[OK_GESTURE]', # 🙆 person gesturing OK
    '\U0001f481': '[INFORMATION]', # 💁 person tipping hand
    '\U0001f64b': '[RAISING_HAND]', # 🙋 person raising hand
    '\U0001f647': '[BOW]',       # 🙇 person bowing
    '\U0001f64c': '[CELEBRATION]', # 🙌 raising hands
    '\U0001f64f': '[PRAYER]',    # 🙏 folded hands
    
    # Various symbols
    '\u00a9\ufe0f': '(C)',       # ©️ copyright
    '\u00a9': '(C)',             # © copyright
    '\u00ae\ufe0f': '(R)',       # ®️ registered
    '\u00ae': '(R)',             # ® registered
    '\u2122\ufe0f': '(TM)',      # ™️ trade mark
    '\u2122': '(TM)',            # ™ trade mark
    
    # Common programming/documentation symbols
    '\u2713': '[DONE]',          # ✓ check mark  
    '\u2717': '[X]',             # ✗ ballot x
    '\u2500': '-',               # ─ box drawings light horizontal
    '\u2502': '|',               # │ box drawings light vertical
    '\u250c': '+',               # ┌ box drawings light down and right
    '\u2510': '+',               # ┐ box drawings light down and left
    '\u2514': '+',               # └ box drawings light up and right
    '\u2518': '+',               # ┘ box drawings light up and left
    '\u251c': '+',               # ├ box drawings light vertical and right
    '\u2524': '+',               # ┤ box drawings light vertical and left
    '\u252c': '+',               # ┬ box drawings light down and horizontal
    '\u2534': '+',               # ┴ box drawings light up and horizontal
    '\u253c': '+',               # ┼ box drawings light vertical and horizontal
    
    # Smart quotes and dashes (very common in documents)
    '\u2018': "'",               # ' left single quotation mark
    '\u2019': "'",               # ' right single quotation mark
    '\u201a': ',',               # ‚ single low-9 quotation mark
    '\u201c': '"',               # " left double quotation mark
    '\u201d': '"',               # " right double quotation mark
    '\u201e': ',,',              # „ double low-9 quotation mark
    '\u2013': '-',               # – en dash
    '\u2014': '--',              # — em dash
    '\u2015': '---',             # ― horizontal bar
    '\u2026': '...',             # … horizontal ellipsis
    
    # Degree and temperature symbols  
    '\u00b0': ' degrees',        # ° degree sign
    '\u2103': 'C',               # ℃ degree celsius
    '\u2109': 'F',               # ℉ degree fahrenheit
    '\u212a': 'K',               # K kelvin sign
    
    # Fraction and math symbols
    '\u00bc': '1/4',             # ¼ vulgar fraction one quarter
    '\u00bd': '1/2',             # ½ vulgar fraction one half
    '\u00be': '3/4',             # ¾ vulgar fraction three quarters
    '\u2153': '1/3',             # ⅓ vulgar fraction one third
    '\u2154': '2/3',             # ⅔ vulgar fraction two thirds
    '\u2155': '1/5',             # ⅕ vulgar fraction one fifth
    '\u2156': '2/5',             # ⅖ vulgar fraction two fifths
    '\u2157': '3/5',             # ⅗ vulgar fraction three fifths
    '\u2158': '4/5',             # ⅘ vulgar fraction four fifths
    '\u2159': '1/6',             # ⅙ vulgar fraction one sixth
    '\u215a': '5/6',             # ⅚ vulgar fraction five sixths
    '\u215b': '1/8',             # ⅛ vulgar fraction one eighth
    '\u215c': '3/8',             # ⅜ vulgar fraction three eighths
    '\u215d': '5/8',             # ⅝ vulgar fraction five eighths
    '\u215e': '7/8',             # ⅞ vulgar fraction seven eighths
    '\u00b9': '^1',              # ¹ superscript one
    '\u00b2': '^2',              # ² superscript two
    '\u00b3': '^3',              # ³ superscript three
    '\u2074': '^4',              # ⁴ superscript four
    '\u2075': '^5',              # ⁵ superscript five
    '\u2076': '^6',              # ⁶ superscript six
    '\u2077': '^7',              # ⁷ superscript seven
    '\u2078': '^8',              # ⁸ superscript eight
    '\u2079': '^9',              # ⁹ superscript nine
    '\u207a': '^+',              # ⁺ superscript plus sign
    '\u207b': '^-',              # ⁻ superscript minus
    '\u207c': '^=',              # ⁼ superscript equals sign
    '\u2080': '_0',              # ₀ subscript zero
    '\u2081': '_1',              # ₁ subscript one
    '\u2082': '_2',              # ₂ subscript two
    '\u2083': '_3',              # ₃ subscript three
    '\u2084': '_4',              # ₄ subscript four
    '\u2085': '_5',              # ₅ subscript five
    '\u2086': '_6',              # ₆ subscript six
    '\u2087': '_7',              # ₇ subscript seven
    '\u2088': '_8',              # ₈ subscript eight
    '\u2089': '_9',              # ₉ subscript nine
    '\u208a': '_+',              # ₊ subscript plus sign
    '\u208b': '_-',              # ₋ subscript minus
    '\u208c': '_=',              # ₌ subscript equals sign
    
    # Greek letters (common in math/science)
    '\u03b1': 'alpha',          # α greek small letter alpha
    '\u03b2': 'beta',           # β greek small letter beta
    '\u03b3': 'gamma',          # γ greek small letter gamma
    '\u03b4': 'delta',          # δ greek small letter delta
    '\u03b5': 'epsilon',        # ε greek small letter epsilon
    '\u03b6': 'zeta',           # ζ greek small letter zeta
    '\u03b7': 'eta',            # η greek small letter eta
    '\u03b8': 'theta',          # θ greek small letter theta
    '\u03b9': 'iota',           # ι greek small letter iota
    '\u03ba': 'kappa',          # κ greek small letter kappa
    '\u03bb': 'lambda',         # λ greek small letter lambda
    '\u03bc': 'mu',             # μ greek small letter mu
    '\u03bd': 'nu',             # ν greek small letter nu
    '\u03be': 'xi',             # ξ greek small letter xi
    '\u03bf': 'omicron',        # ο greek small letter omicron
    '\u03c0': 'pi',             # π greek small letter pi
    '\u03c1': 'rho',            # ρ greek small letter rho
    '\u03c3': 'sigma',          # σ greek small letter sigma
    '\u03c4': 'tau',            # τ greek small letter tau
    '\u03c5': 'upsilon',        # υ greek small letter upsilon
    '\u03c6': 'phi',            # φ greek small letter phi
    '\u03c7': 'chi',            # χ greek small letter chi
    '\u03c8': 'psi',            # ψ greek small letter psi
    '\u03c9': 'omega',          # ω greek small letter omega
    '\u0391': 'Alpha',          # Α greek capital letter alpha
    '\u0392': 'Beta',           # Β greek capital letter beta
    '\u0393': 'Gamma',          # Γ greek capital letter gamma
    '\u0394': 'Delta',          # Δ greek capital letter delta
    '\u0395': 'Epsilon',        # Ε greek capital letter epsilon
    '\u0396': 'Zeta',           # Ζ greek capital letter zeta
    '\u0397': 'Eta',            # Η greek capital letter eta
    '\u0398': 'Theta',          # Θ greek capital letter theta
    '\u0399': 'Iota',           # Ι greek capital letter iota
    '\u039a': 'Kappa',          # Κ greek capital letter kappa
    '\u039b': 'Lambda',         # Λ greek capital letter lambda
    '\u039c': 'Mu',             # Μ greek capital letter mu
    '\u039d': 'Nu',             # Ν greek capital letter nu
    '\u039e': 'Xi',             # Ξ greek capital letter xi
    '\u039f': 'Omicron',        # Ο greek capital letter omicron
    '\u03a0': 'Pi',             # Π greek capital letter pi
    '\u03a1': 'Rho',            # Ρ greek capital letter rho
    '\u03a3': 'Sigma',          # Σ greek capital letter sigma
    '\u03a4': 'Tau',            # Τ greek capital letter tau
    '\u03a5': 'Upsilon',        # Υ greek capital letter upsilon
    '\u03a6': 'Phi',            # Φ greek capital letter phi
    '\u03a7': 'Chi',            # Χ greek capital letter chi
    '\u03a8': 'Psi',            # Ψ greek capital letter psi
    '\u03a9': 'Omega',          # Ω greek capital letter omega
    '\u27a1\ufe0f': ' -> ',      # ➡️ right arrow
    '\u27a1': ' -> ',            # ➡ right arrow
    '\u2b05\ufe0f': ' <- ',      # ⬅️ left arrow
    '\u2b05': ' <- ',            # ⬅ left arrow
    '\u2b06\ufe0f': ' ^ ',       # ⬆️ up arrow
    '\u2b06': ' ^ ',             # ⬆ up arrow
    '\u2b07\ufe0f': ' v ',       # ⬇️ down arrow  
    '\u2b07': ' v ',             # ⬇ down arrow
    '\u25b6\ufe0f': '[PLAY]',    # ▶️ play button
    '\u25b6': '[PLAY]',          # ▶ play button
    '\u23f8\ufe0f': '[PAUSE]',   # ⏸️ pause button
    '\u23f8': '[PAUSE]',         # ⏸ pause button
    '\u23ef\ufe0f': '[PLAY_PAUSE]', # ⏯️ play or pause button
    '\u23ef': '[PLAY_PAUSE]',    # ⏯ play or pause button
    '\u23f9\ufe0f': '[STOP_BUTTON]', # ⏹️ stop button
    '\u23f9': '[STOP_BUTTON]',   # ⏹ stop button
    '\u23fa\ufe0f': '[RECORD]',  # ⏺️ record button
    '\u23fa': '[RECORD]',        # ⏺ record button
    '\u23ed\ufe0f': '[NEXT]',    # ⏭️ next track button
    '\u23ed': '[NEXT]',          # ⏭ next track button
    '\u23ee\ufe0f': '[PREV]',    # ⏮️ last track button
    '\u23ee': '[PREV]',          # ⏮ last track button
    '\u23e9': '[FAST_FORWARD]',  # ⏩ fast-forward button
    '\u23ea': '[REWIND]',        # ⏪ fast reverse button
    '\u23eb': '[SKIP_FORWARD]',  # ⏫ fast up button
    '\u23ec': '[SKIP_BACK]',     # ⏬ fast down button
    '\u25c0\ufe0f': '[REVERSE]', # ◀️ reverse button
    '\u25c0': '[REVERSE]',       # ◀ reverse button
    '\U0001f53c': '[UP_BUTTON]', # 🔼 upwards button
    '\U0001f53d': '[DOWN_BUTTON]', # 🔽 downwards button
    
    # Math and currency symbols
    '\u00b1': '+/-',             # ± plus-minus sign
    '\u00d7': 'x',               # × multiplication sign
    '\u00f7': '/',               # ÷ division sign
    '\u221e': 'infinity',        # ∞ infinity
    '\u2260': '!=',              # ≠ not equal to
    '\u2264': '<=',              # ≤ less-than or equal to  
    '\u2265': '>=',              # ≥ greater-than or equal to
    '\u00b0': ' degrees',        # ° degree sign
    '\u2103': 'C',               # ℃ degree celsius
    '\u2109': 'F',               # ℉ degree fahrenheit
    '\u00a3': 'GBP',             # £ pound sign
    '\u00a5': 'YEN',             # ¥ yen sign
    '\u20ac': 'EUR',             # € euro sign
    '\u0024': 'USD',             # $ dollar sign
    '\u00a2': 'CENT',            # ¢ cent sign
    
    # Punctuation and special characters
    '\u2026': '...',             # … horizontal ellipsis
    '\u2018': "'",               # ' left single quotation mark
    '\u2019': "'",               # ' right single quotation mark  
    '\u201c': '"',               # " left double quotation mark
    '\u201d': '"',               # " right double quotation mark
    '\u2013': '-',               # – en dash
    '\u2014': '--',              # — em dash
    '\u00ab': '<<',              # « left-pointing double angle quotation mark
    '\u00bb': '>>',              # » right-pointing double angle quotation mark
    
    # Musical symbols  
    '\u266a': '[NOTE]',          # ♪ eighth note
    '\u266b': '[NOTES]',         # ♫ beamed eighth notes
    '\u266c': '[NOTES_2]',       # ♬ beamed sixteenth notes
    '\u266d': 'b',               # ♭ music flat sign
    '\u266e': 'natural',         # ♮ music natural sign
    '\u266f': '#',               # ♯ music sharp sign
    
    # Hearts and shapes
    '\u2665\ufe0f': '[HEART]',   # ♥️ heart suit
    '\u2665': '[HEART]',         # ♥ heart suit
    '\u2666\ufe0f': '[DIAMOND]', # ♦️ diamond suit
    '\u2666': '[DIAMOND]',       # ♦ diamond suit
    '\u2663\ufe0f': '[CLUB]',    # ♣️ club suit
    '\u2663': '[CLUB]',          # ♣ club suit
    '\u2660\ufe0f': '[SPADE]',   # ♠️ spade suit  
    '\u2660': '[SPADE]',         # ♠ spade suit
    '\U0001f494': '[BROKEN_HEART]', # 💔 broken heart
    '\U0001f495': '[TWO_HEARTS]', # 💕 two hearts
    '\U0001f496': '[SPARKLING_HEART]', # 💖 sparkling heart
    '\U0001f497': '[GROWING_HEART]', # 💗 growing heart
    '\U0001f498': '[HEART_ARROW]', # 💘 heart with arrow
    '\U0001f499': '[BLUE_HEART]', # 💙 blue heart
    '\U0001f49a': '[GREEN_HEART]', # 💚 green heart
    '\U0001f49b': '[YELLOW_HEART]', # 💛 yellow heart
    '\U0001f49c': '[PURPLE_HEART]', # 💜 purple heart
    '\U0001f5a4': '[BLACK_HEART]', # 🖤 black heart
    '\U0001f90d': '[WHITE_HEART]', # 🤍 white heart
    '\U0001f90e': '[BROWN_HEART]', # 🤎 brown heart
    '\U0001f9e1': '[ORANGE_HEART]', # 🧡 orange heart
    
    # Stars and sparkles
    '\u2b50': '[STAR]',          # ⭐ star
    '\u2728': '[SPARKLES]',      # ✨ sparkles
    '\u1f31f': '[STAR_2]',       # 🌟 glowing star
    '\u1f320': '[STAR_3]',       # 🌠 shooting star
    '\u2604\ufe0f': '[COMET]',   # ☄️ comet
    '\u2604': '[COMET]',         # ☄ comet
    
    # Zodiac and religious symbols
    '\u2648': '[ARIES]',         # ♈ aries
    '\u2649': '[TAURUS]',        # ♉ taurus  
    '\u264a': '[GEMINI]',        # ♊ gemini
    '\u264b': '[CANCER]',        # ♋ cancer
    '\u264c': '[LEO]',           # ♌ leo
    '\u264d': '[VIRGO]',         # ♍ virgo
    '\u264e': '[LIBRA]',         # ♎ libra
    '\u264f': '[SCORPIO]',       # ♏ scorpio
    '\u2650': '[SAGITTARIUS]',   # ♐ sagittarius
    '\u2651': '[CAPRICORN]',     # ♑ capricorn
    '\u2652': '[AQUARIUS]',      # ♒ aquarius
    '\u2653': '[PISCES]',        # ♓ pisces
    '\u26ce': '[OPHIUCHUS]',     # ⛎ ophiuchus
    '\u271d\ufe0f': '[CROSS]',   # ✝️ latin cross
    '\u271d': '[CROSS]',         # ✝ latin cross
    '\u262a\ufe0f': '[ISLAM]',   # ☪️ star and crescent
    '\u262a': '[ISLAM]',         # ☪ star and crescent
    '\u262e\ufe0f': '[PEACE_SYMBOL]', # ☮️ peace symbol
    '\u262e': '[PEACE_SYMBOL]',  # ☮ peace symbol
    '\u2721\ufe0f': '[STAR_DAVID]', # ✡️ star of david
    '\u2721': '[STAR_DAVID]',    # ✡ star of david
    '\u2638\ufe0f': '[WHEEL_DHARMA]', # ☸️ wheel of dharma
    '\u2638': '[WHEEL_DHARMA]',  # ☸ wheel of dharma
    '\u262f\ufe0f': '[YIN_YANG]', # ☯️ yin yang
    '\u262f': '[YIN_YANG]',      # ☯ yin yang
    
    # Gaming and entertainment
    '\U0001f3ae': '[GAME]',      # 🎮 video game
    '\U0001f579\ufe0f': '[JOYSTICK]', # 🕹️ joystick
    '\U0001f579': '[JOYSTICK]',  # 🕹 joystick
    '\U0001f3b1': '[POOL]',      # 🎱 pool 8 ball
    '\U0001f3b0': '[SLOT]',      # 🎰 slot machine
    '\U0001f0cf': '[JOKER]',     # 🃏 joker
    '\U0001f3ad': '[THEATER]',   # 🎭 performing arts
    '\U0001f3a8': '[PALETTE]',   # 🎨 artist palette
    '\U0001f3aa': '[CIRCUS]',    # 🎪 circus tent
    '\U0001f3ab': '[TICKET]',    # 🎫 ticket
    '\U0001f39f\ufe0f': '[TICKETS]', # 🎟️ admission tickets
    '\U0001f39f': '[TICKETS]',   # 🎟 admission tickets
    '\U0001f3ac': '[CLAPPER]',   # 🎬 clapper board
    '\U0001f4f7': '[CAMERA]',    # 📷 camera
    '\U0001f4f9': '[CAMCORDER]', # 📹 video camera
    '\U0001f4fa': '[TV]',        # 📺 television
    '\U0001f4fb': '[RADIO]',     # 📻 radio
    '\U0001f4fc': '[VCR]',       # 📼 videocassette
    
    # Food and drink (sample - there are many more)
    '\U0001f354': '[BURGER]',    # 🍔 hamburger
    '\U0001f355': '[PIZZA]',     # 🍕 pizza
    '\U0001f356': '[MEAT]',      # 🍖 meat on bone
    '\U0001f357': '[CHICKEN]',   # 🍗 poultry leg
    '\U0001f35e': '[BREAD]',     # 🍞 bread
    '\U0001f35f': '[FRIES]',     # 🍟 french fries
    '\U0001f360': '[SWEET_POTATO]', # 🍠 roasted sweet potato
    '\U0001f361': '[DANGO]',     # 🍡 dango
    '\U0001f362': '[ODEN]',      # 🍢 oden
    '\U0001f363': '[SUSHI]',     # 🍣 sushi
    '\U0001f364': '[FRIED_SHRIMP]', # 🍤 fried shrimp
    '\U0001f365': '[FISH_CAKE]', # 🍥 fish cake with swirl
    '\U0001f366': '[ICE_CREAM]', # 🍦 soft ice cream
    '\U0001f367': '[SHAVED_ICE]', # 🍧 shaved ice
    '\U0001f368': '[ICE_CREAM_2]', # 🍨 ice cream
    '\U0001f369': '[DONUT]',     # 🍩 doughnut
    '\U0001f36a': '[COOKIE]',    # 🍪 cookie
    '\U0001f36b': '[CHOCOLATE]', # 🍫 chocolate bar
    '\U0001f36c': '[CANDY]',     # 🍬 candy
    '\U0001f36d': '[LOLLIPOP]',  # 🍭 lollipop
    '\U0001f36e': '[CUSTARD]',   # 🍮 custard
    '\U0001f36f': '[HONEY]',     # 🍯 honey pot
    '\U0001f370': '[CAKE]',      # 🍰 shortcake
    '\U0001f371': '[BENTO]',     # 🍱 bento box
    '\U0001f372': '[STEW]',      # 🍲 pot of food
    '\U0001f373': '[COOKING]',   # 🍳 cooking
    '\U0001f374': '[FORK_KNIFE]', # 🍴 fork and knife
    '\U0001f375': '[TEA]',       # 🍵 teacup without handle
    '\U0001f376': '[SAKE]',      # 🍶 sake
    '\U0001f377': '[WINE]',      # 🍷 wine glass
    '\U0001f378': '[COCKTAIL]',  # 🍸 cocktail glass
    '\U0001f379': '[TROPICAL_DRINK]', # 🍹 tropical drink
    '\U0001f37a': '[BEER]',      # 🍺 beer mug
    '\U0001f37b': '[CHEERS]',    # 🍻 clinking beer mugs
    '\U0001f37c': '[BABY_BOTTLE]', # 🍼 baby bottle
}

# Code file extensions - these SHOULD be cleaned of Unicode (keep ASCII only)
CODE_FILE_EXTENSIONS = {
    '.py', '.js', '.ts', '.jsx', '.tsx', '.html', '.css', '.xml', '.json',
    '.sh', '.bat', '.ps1', '.sql', '.r', '.m', '.scala',
    '.java', '.c', '.cpp', '.h', '.hpp', '.cs', '.php',
    '.rb', '.go', '.rs', '.swift', '.kt', '.dart', '.yaml', '.yml'
}

# Text/documentation file extensions - these should KEEP Unicode (no cleaning)
TEXT_FILE_EXTENSIONS = {
    '.md', '.txt', '.rst', '.log', '.csv', '.tsv',
    '.cfg', '.conf', '.ini', '.toml'
}

def clean_unicode_from_text(text: str) -> str:
    """
    Clean Unicode characters from text using the replacement mapping.
    """
    cleaned = text
    
    # Apply specific replacements first
    for unicode_char, replacement in UNICODE_REPLACEMENTS.items():
        if unicode_char in cleaned:
            cleaned = cleaned.replace(unicode_char, replacement)
    
    # Remove any remaining non-ASCII characters (fallback)
    # This regex finds any character that's not in the ASCII range (0-127)
    cleaned = re.sub(r'[^\x00-\x7F]', '', cleaned)
    
    return cleaned

def should_process_file(file_path: Path, process_text_files: bool = False) -> bool:
    """
    Determine if a file should be processed for Unicode cleanup.
    By default, only processes CODE files for Unicode removal.
    """
    # Skip binary files, hidden files, and directories
    if file_path.is_dir() or file_path.name.startswith('.'):
        return False
    
    # Skip this script itself to avoid self-modification
    if file_path.name == 'unicode_cleanup.py':
        return False
    
    # Skip common binary/system files
    skip_patterns = {
        '__pycache__', '.git', '.svn', '.hg', 'node_modules',
        '.exe', '.dll', '.so', '.dylib', '.bin', '.db', '.sqlite',
        '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.ico', '.svg',
        '.mp3', '.mp4', '.avi', '.mov', '.wav', '.pdf', '.zip', '.tar', '.gz'
    }
    
    if any(pattern in str(file_path).lower() for pattern in skip_patterns):
        return False
    
    # Process CODE files (remove Unicode from these)
    if file_path.suffix.lower() in CODE_FILE_EXTENSIONS:
        return True
    
    # Process TEXT files only if explicitly requested
    if process_text_files and file_path.suffix.lower() in TEXT_FILE_EXTENSIONS:
        return True
    
    # For files without extensions, try to detect if they're text
    if not file_path.suffix:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                # Read first 1024 bytes to check if it's text
                sample = f.read(1024)
                return True
        except (UnicodeDecodeError, PermissionError):
            return False
    
    return False

def process_file(file_path: Path) -> tuple[bool, str]:
    """
    Process a single file to remove Unicode characters.
    Returns (success, message).
    """
    try:
        # Read the file
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                original_content = f.read()
        except UnicodeDecodeError:
            # Try with different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            original_content = None
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        original_content = f.read()
                    break
                except UnicodeDecodeError:
                    continue
            
            if original_content is None:
                return False, f"Could not decode file with any encoding"
        
        # Clean the content
        cleaned_content = clean_unicode_from_text(original_content)
        
        # Only write back if there were changes
        if cleaned_content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(cleaned_content)
            
            num_changes = len(original_content) - len(cleaned_content)
            return True, f"Cleaned {num_changes} Unicode characters"
        else:
            return True, "No Unicode characters found"
            
    except PermissionError:
        return False, "Permission denied"
    except Exception as e:
        return False, f"Error: {str(e)}"

def main():
    """Main function to run the Unicode cleanup."""
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='Remove Unicode characters and emojis from text files',
        epilog='''
Examples:
  python unicode_cleanup.py                    # Clean Unicode from CODE files only (.py, .js, etc.)
  python unicode_cleanup.py .py .js           # Clean Unicode from specific code file types
  python unicode_cleanup.py --include-text    # Clean from BOTH code AND text files
  python unicode_cleanup.py --all             # Clean from ALL detectable files
        ''',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        'extensions',
        nargs='*',
        help='File extensions to process (e.g., .py .js .ts). If none specified, processes all code files.'
    )
    
    parser.add_argument(
        '--include-text',
        action='store_true',
        help='Also process text/documentation files (.txt, .md, etc.) - normally these are skipped'
    )
    
    parser.add_argument(
        '--all',
        action='store_true',
        help='Process ALL file types (both code and text files)'
    )
    
    parser.add_argument(
        '--include-code',
        action='store_true',
        help='Include code files (WARNING: may break functional Unicode in strings/comments)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be processed without making changes'
    )
    
    args = parser.parse_args()
    
    print("Unicode Character Cleanup Script")
    print("=" * 50)
    
    # Determine processing mode
    process_text_files = args.all or args.include_text
    
    if args.all:
        print("Processing ALL file types (removing Unicode from both code and text files)...")
    elif args.include_text:
        print("Processing CODE files (.py, .js, etc.) AND TEXT files (.txt, .md, etc.)...")
        print("Unicode will be REMOVED from both types")
    else:
        print("Processing CODE files ONLY (.py, .js, .ts, etc.)...")
        print("TEXT/documentation files (.txt, .md, etc.) will be SKIPPED to preserve Unicode")
    
    if args.extensions:
        # Convert user-provided extensions to lowercase and ensure they start with '.'
        global CODE_FILE_EXTENSIONS
        user_extensions = set()
        for ext in args.extensions:
            if not ext.startswith('.'):
                ext = '.' + ext
            user_extensions.add(ext.lower())
        CODE_FILE_EXTENSIONS = user_extensions
        print(f"Custom file extensions to process: {', '.join(sorted(CODE_FILE_EXTENSIONS))}")
    else:
        print(f"Code file extensions: {', '.join(sorted(CODE_FILE_EXTENSIONS))}")
        if process_text_files:
            print(f"Text file extensions: {', '.join(sorted(TEXT_FILE_EXTENSIONS))}")
    
    if args.dry_run:
        print("DRY RUN MODE - No files will be modified")
    
    print("Scanning for files to clean...")
    
    # Get current directory
    current_dir = Path('.')
    
    # Find all files to process
    files_to_process = []
    for file_path in current_dir.rglob('*'):
        if should_process_file(file_path, process_text_files):
            files_to_process.append(file_path)
    
    if not files_to_process:
        print("No files found to process.")
        return
    
    print(f"Found {len(files_to_process)} files to process.")
    print()
    
    # Process each file
    processed = 0
    cleaned = 0
    errors = 0
    
    for file_path in files_to_process:
        try:
            if args.dry_run:
                # For dry run, just check if file contains Unicode characters
                try:
                    # Use same encoding fallback as normal processing
                    content = None
                    encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
                    
                    for encoding in encodings:
                        try:
                            with open(file_path, 'r', encoding=encoding) as f:
                                content = f.read()
                            break
                        except UnicodeDecodeError:
                            continue
                    
                    if content is None:
                        errors += 1
                        print(f"[DRY RUN] Cannot decode file with any encoding: {file_path}")
                        continue
                    
                    cleaned_content = clean_unicode_from_text(content)
                    
                    if cleaned_content != content:
                        # Count actual Unicode characters that would be replaced/removed
                        unicode_chars_found = []
                        for char in content:
                            if ord(char) > 127:  # Non-ASCII character
                                if char not in unicode_chars_found:
                                    unicode_chars_found.append(char)
                        
                        total_unicode_chars = sum(1 for char in content if ord(char) > 127)
                        unique_unicode_chars = len(unicode_chars_found)
                        
                        if total_unicode_chars > 0:
                            print(f"[DRY RUN] Would clean {total_unicode_chars} Unicode characters ({unique_unicode_chars} unique) from: {file_path}")
                            # Show first few unique characters for reference
                            if unique_unicode_chars <= 3:
                                chars_display = ', '.join(f"'{char}'" for char in unicode_chars_found)
                                print(f"          Characters: {chars_display}")
                            cleaned += 1
                        else:
                            print(f"[DRY RUN] Would apply replacements but no raw Unicode found: {file_path}")
                    else:
                        print(f"[DRY RUN] No changes needed: {file_path}")
                    processed += 1
                    
                except Exception as e:
                    errors += 1
                    print(f"[DRY RUN] Cannot read: {file_path} - {str(e)}")
            else:
                # Normal processing
                success, message = process_file(file_path)
                
                if success:
                    processed += 1
                    if "Cleaned" in message:
                        cleaned += 1
                        print(f"[DONE] {file_path}: {message}")
                    else:
                        print(f"[OK] {file_path}: {message}")
                else:
                    errors += 1
                    print(f"[ERROR] {file_path}: {message}")
                
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            break
        except Exception as e:
            errors += 1
            print(f"[ERROR] {file_path}: Unexpected error: {str(e)}")
    
    # Summary
    print()
    print("=" * 50)
    if args.dry_run:
        print(f"DRY RUN COMPLETE!")
        print(f"Files scanned: {processed}")
        print(f"Files that would be cleaned: {cleaned}")
        print(f"Files with errors: {errors}")
        
        if cleaned > 0:
            print(f"\n{cleaned} files would have Unicode characters removed.")
            print("Run without --dry-run to actually clean the files.")
    else:
        print(f"PROCESSING COMPLETE!")
        print(f"Files processed: {processed}")
        print(f"Files cleaned: {cleaned}")
        print(f"Errors: {errors}")
        
        if cleaned > 0:
            print(f"\n{cleaned} files had Unicode characters removed.")
    
    if errors > 0:
        print(f"\n{errors} files could not be processed.")

if __name__ == "__main__":
    main()