# -*- coding: utf-8 -*-
import os
import re
import json
from pathlib import Path
from html import escape

try:
    from dotenv import load_dotenv
except Exception:
    load_dotenv = None

if load_dotenv:
    load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
GENERATED_DIR = BASE_DIR / "static" / "generated"
GENERATED_DIR.mkdir(parents=True, exist_ok=True)

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()


def _safe_slug(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")[:40] or "storybook"


def _theme_key(theme: str) -> str:
    t = (theme or "").strip().lower()
    if "space" in t:
        return "space"
    if "jungle" in t:
        return "jungle"
    if "ocean" in t or "sea" in t:
        return "ocean"
    if "princess" in t or "castle" in t or "fairytale" in t or "fairy" in t:
        return "castle"
    if "hero" in t or "superhero" in t:
        return "hero"
    if "bedtime" in t or "moon" in t or "sleep" in t:
        return "bedtime"
    return "generic"


def _fallback_pages(child_name, parent_name, relationship, theme, dedication):
    key = _theme_key(theme)

    story_map = {
        "space": [
            {
                "title": f"{child_name} and the Silver Signal",
                "text": f"One sparkling evening, {child_name} noticed a silver light pulsing beyond the window. It blinked in a steady rhythm, almost like a secret invitation meant for one brave explorer. {parent_name}, the loving {relationship.lower()}, smiled and said that the biggest adventures often begin with a tiny moment of curiosity. Outside, the air felt calm and full of possibility. When {child_name} stepped closer, a moon-bright ship drifted down through the stars and opened its shining door. The adventure ahead would ask for courage, imagination, and a heart full of wonder."
            },
            {
                "title": "The Mission Among the Stars",
                "text": f"Inside the little ship, {child_name} met a cheerful guide who explained that several faraway planets had forgotten how to dream. Their skies were dim, their music was quiet, and their nights no longer glowed with hope. Only someone with a bright heart could carry the missing light back to them. Remembering the gentle encouragement always shared by {parent_name}, {child_name} said yes without hesitation. Soon the ship raced past constellations, moon dust, and ribbons of glowing color, carrying a very important mission into the deep blue universe."
            },
            {
                "title": "Rings, Comets, and Brave Choices",
                "text": f"The journey was not easy. {child_name} crossed sparkling rings, floated beside playful comets, and listened to a sleepy constellation that needed help finding its shape again. At every stop, kindness mattered as much as bravery. Instead of rushing ahead, {child_name} took time to listen, help, and encourage others. With every caring action, the starlight grew stronger. The universe seemed to notice. Tiny planets began to glow again, and even the quietest corners of space warmed with color. {child_name} realized that real heroism is not being the loudest, but being the one who chooses light."
            },
            {
                "title": "A Sky Full of Dreams",
                "text": f"When the final beam of lost starlight was returned, the sky transformed into a grand celebration. Constellations shimmered like chandeliers, moons hummed gentle music, and golden sparks danced across the dark velvet night. Across the heavens, the stars spelled out {child_name}'s name in bright silver trails. It was their way of saying thank you. On the journey home, {child_name} held that magical feeling close. {dedication or f'And back on Earth, {parent_name} welcomed {child_name} with pride, love, and the beautiful reminder that a brave heart can light the whole universe.'}"
            },
        ],
        "jungle": [
            {
                "title": f"Morning at the Singing Jungle",
                "text": f"At sunrise, {child_name} stepped into a jungle where every leaf shimmered like polished emerald glass. Birds sang from hidden branches, warm light poured through the trees, and the air carried the scent of rain and wildflowers. It felt like a place built from wonder. {parent_name}, the caring {relationship.lower()}, had always said that the best journeys begin with kindness and open eyes. Soon, a tiny parrot fluttered close, worried and lost. It needed help finding the Rainbow Tree, the one place in the jungle where every path made sense again. Without delay, {child_name} promised to help."
            },
            {
                "title": "Friends Along the Forest Trail",
                "text": f"The deeper {child_name} went, the more alive the jungle became. Gentle elephants offered guidance with low, musical calls. Playful monkeys pointed toward swinging vines and hidden bridges. Butterflies rose in sparkling clouds whenever the path seemed uncertain. Still, this was no simple walk. There were muddy tracks to follow, vine riddles to solve, and a glittering river to cross. Instead of giving up, {child_name} stayed calm and thoughtful. Every problem became easier when faced with patience. Every step forward made the jungle feel less mysterious and more like a place that trusted brave hearts."
            },
            {
                "title": "The Rainbow Tree",
                "text": f"At last, the great Rainbow Tree appeared, glowing with colors that moved like sunlight on water. Its roots curled gently through the earth, and its branches reached so high they seemed to touch the clouds. The little parrot hurried to its nest, safe and happy at last. In that moment, the whole jungle brightened as if it had been waiting for this kindness to happen. Flowers opened wider, streams shone brighter, and even the wind sounded like applause. {child_name} discovered that courage is powerful, but courage joined with kindness can change an entire world."
            },
            {
                "title": "The Forest Feels Like Home",
                "text": f"By sunset, the jungle gathered to celebrate. Lantern bugs glowed among the trees, the monkeys performed joyful flips, and the elephants bowed with quiet respect. {child_name} felt proud, not because of praise, but because helping someone in need had made the whole day meaningful. On the way home, the jungle path looked softer and more familiar than before. {dedication or f'And when {parent_name} welcomed {child_name} back with love and warmth, it became clear that the greatest adventures always lead us back to the people who believe in us most.'}"
            },
        ],
        "ocean": [
            {
                "title": f"The Whispering Shell",
                "text": f"One magical morning, {child_name} found a pearl-colored shell resting near the shore. When held close, it did not sound like an ordinary shell at all. It whispered of coral palaces, hidden pathways, and a treasure the ocean could not protect alone. {parent_name}, the loving {relationship.lower()}, encouraged {child_name} to trust both wonder and wisdom. With one deep breath, one brave step, and one glowing invitation from the sea, the water opened into a shimmering underwater world where everything felt alive with music, light, and mystery."
            },
            {
                "title": "The Coral Kingdom",
                "text": f"Below the waves, dolphins raced like silver arrows and towers of coral glowed in pink, gold, and blue. Friendly sea turtles guided {child_name} through quiet arches and gardens of swaying kelp. But the kingdom had a problem. The Pearl of Courage was missing, and without it, the deepest waters had grown uncertain and dim. Only someone steady, calm, and brave could follow the scattered clues. Remembering the strength that {parent_name} always saw inside, {child_name} accepted the task and swam onward with careful focus."
            },
            {
                "title": "Clues in the Blue",
                "text": f"The search led through echoing caves, starfish pathways, and a maze of moonlit currents. At times the ocean looked enormous, but {child_name} did not let fear decide the story. Instead, there was patience, observation, and trust. A glimmer beneath a curtain of sea grass revealed the missing pearl at last, hidden where only a truly thoughtful explorer would look. When {child_name} lifted it carefully, warm light spread through the water in soft rings. The ocean began to sing again, and the kingdom woke like dawn under the sea."
            },
            {
                "title": "Treasure of a Brave Heart",
                "text": f"When the Pearl of Courage returned to its place, the underwater kingdom celebrated with dancing light and sparkling bubbles. The dolphins circled in joy, coral towers shimmered brighter than before, and the shell that began the journey hummed a song of thanks. {child_name} had not won treasure by taking it, but by restoring it. That made the adventure more beautiful than gold. {dedication or f'Back at shore, {parent_name} greeted {child_name} with pride and affection, reminding them that calm hearts, kind choices, and brave actions create the finest treasures of all.'}"
            },
        ],
        "castle": [
            {
                "title": f"The Gate of Silver Light",
                "text": f"Beyond the clouds stood the Castle of Dreams, and one bright morning its silver gate opened only for {child_name}. The towers gleamed like moonlit glass, banners floated without wind, and music drifted gently through the air. It was the sort of place that seemed to appear only for those ready to discover something important about themselves. {parent_name}, the caring {relationship.lower()}, had always believed that courage can look quiet and graceful. Holding that thought close, {child_name} stepped through the gate and entered a palace filled with wonder."
            },
            {
                "title": "Four Doors, Four Lessons",
                "text": f"Inside the castle, floating lanterns guided {child_name} toward four beautiful doors. One asked for patience. One asked for imagination. One asked for joy. One asked for confidence. Each room held a gentle challenge rather than a frightening one, because this was a place where growth mattered more than winning quickly. {child_name} solved musical riddles, arranged glowing stars, and crossed a mirrored hall by believing in each careful step. The castle seemed to brighten with every success, as if it had been waiting for exactly this kind of heart."
            },
            {
                "title": "The Highest Tower",
                "text": f"At the top of the castle, the final chamber opened to the sky. There, beneath soft clouds and golden light, a crown of starlight rested upon a velvet cushion. It was not a reward for being perfect. It was a symbol of becoming brave enough to trust your own gifts. When {child_name} lifted the crown, the entire castle shimmered in approval. In that quiet shining moment, {child_name} understood that confidence is not loud. It is the calm voice inside that says, keep going, you can do this."
            },
            {
                "title": "Royal in Heart",
                "text": f"As evening wrapped the castle in rose and gold, {child_name} walked back through the silver gate with a brighter spirit than before. The real magic of the palace was not hidden in treasure rooms or jeweled halls. It was the discovery that kindness, imagination, patience, and belief in oneself can open any door. {dedication or f'And when {parent_name} welcomed {child_name} home, it felt clear that the truest royalty is found in a loving heart and the courage to shine as yourself.'}"
            },
        ],
        "hero": [
            {
                "title": f"The Day the City Needed {child_name}",
                "text": f"On a bright and bustling morning, {child_name} noticed something unusual across the city skyline. Lights flickered, the breeze carried worried whispers, and even the tallest buildings seemed to be waiting for help. Then a glowing wristband appeared with a soft pulse of power, fitting perfectly as if it had always belonged there. {parent_name}, the supportive {relationship.lower()}, had often said that true strength begins with a kind heart. Taking a deep breath, {child_name} stepped forward, ready to discover what kind of hero the day was asking for."
            },
            {
                "title": "Power with Purpose",
                "text": f"The city was not looking for a hero who would simply race around showing off. It needed someone who could listen, think clearly, and help people feel safe. {child_name} stopped a runaway delivery drone, guided a frightened puppy back home, and restored power to a neighborhood playground by solving a clever pattern of glowing signals. Every rescue required quick thinking and compassion. Bit by bit, the city grew calmer. The people smiled again, because they could feel that this hero cared about more than victory."
            },
            {
                "title": "The Brightest Strength",
                "text": f"At sunset, the biggest challenge arrived: a wave of darkness sweeping over the skyline. Instead of fighting with anger, {child_name} used courage, patience, and every lesson learned that day. A beam of warm light burst from the glowing wristband, powered by kindness and belief. The darkness faded. Windows lit up again. The city sparkled brighter than before. In that shining moment, {child_name} understood that the strongest heroes are the ones who protect hope."
            },
            {
                "title": "A Hero Comes Home",
                "text": f"As the stars appeared above the city, cheers echoed between the buildings and the glowing wristband softened into a quiet golden glow. {child_name} returned home carrying not pride alone, but a deeper truth: bravery is most powerful when guided by care. {dedication or f'And when {parent_name} smiled with love and pride, {child_name} knew that every great hero begins with the simple choice to help, to protect, and to believe in what is good.'}"
            },
        ],
        "bedtime": [
            {
                "title": f"Moonlight at the Window",
                "text": f"The evening was soft and still when {child_name} noticed moonlight resting like silver silk across the bedroom floor. The curtains moved gently, the stars twinkled with quiet purpose, and the whole room felt wrapped in calm wonder. {parent_name}, the loving {relationship.lower()}, whispered that nighttime is not the end of adventure, but the beginning of the gentlest kind. When {child_name} climbed into bed, a tiny glowing star floated near the pillow and invited them into a dream where comfort and magic walked hand in hand."
            },
            {
                "title": "The Sleepy Sky Path",
                "text": f"Together they drifted along a glowing sky path lined with clouds as soft as blankets. Friendly moons nodded hello, lantern stars hummed lullabies, and every step felt warm and safe. Along the way, {child_name} helped a little cloud find its sparkle and a sleepy comet remember its path home. There was no hurry and no fear. The dream moved with gentle confidence, teaching that even quiet hearts can do beautiful things. Everywhere {child_name} looked, the night seemed to glow with peace."
            },
            {
                "title": "The Pillow Palace",
                "text": f"At the end of the glowing sky path stood the Pillow Palace, where dreams are carefully folded and tucked into the night. Inside, silver lights floated like fireflies and lullabies drifted through moonlit halls. There, {child_name} discovered a secret gift: the calm courage to rest, trust, and wake brighter tomorrow. It was the sort of magic that does not shout. It simply stays with you, quietly making your heart feel steady and loved."
            },
            {
                "title": "Dreams to Keep",
                "text": f"When morning began to rise, the glowing star guided {child_name} back to bed just before sunrise touched the sky. The room looked the same, yet everything felt a little softer and more beautiful than before. The adventure had left behind peace, wonder, and a smile meant to last all day. {dedication or f'And with {parent_name} nearby, {child_name} drifted into sleep knowing that love is the safest magic, and every new morning carries fresh wonder.'}"
            },
        ],
        "generic": [
            {
                "title": f"{child_name} and the Whispering Morning",
                "text": f"One bright morning, {child_name} woke with the feeling that something magical was waiting just beyond the ordinary. {parent_name}, the loving {relationship.lower()}, smiled and said that adventure often begins when brave hearts pay attention. The sky looked softer than usual, the breeze carried a secret, and the whole day seemed full of promise. With curiosity leading the way, {child_name} stepped forward and let wonder open the first page of a brand-new journey."
            },
            {
                "title": f"The Path of {theme}",
                "text": f"Soon a glowing path appeared, shaped by the magic of {theme.lower()}. Along it were kind clues, surprising turns, and small moments that asked for patience, courage, and imagination. Whenever the road felt uncertain, {child_name} remembered the warmth and encouragement always shared by {parent_name}. That memory made every step stronger. The adventure grew brighter with each good choice, showing that the heart of a story is not only where you go, but how lovingly you travel."
            },
            {
                "title": "A Door of Wonder",
                "text": f"At the end of the path stood a beautiful hidden door covered in soft golden light. It opened only when touched with honesty, kindness, and courage. When {child_name} reached for the handle, it swung open to reveal a world more beautiful than imagination alone could make. It was filled with laughter, color, and hope. {dedication or f'By the time the journey ended, {child_name} understood that the greatest magic was being deeply loved by {parent_name} and carrying that love into every adventure.'}"
            },
            {
                "title": "A Story to Keep Forever",
                "text": f"As evening settled in, {child_name} returned home with a heart full of wonder and a memory meant to last forever. The adventure had brought beautiful sights and magical surprises, but the finest part was what it revealed inside: bravery, kindness, imagination, and love. Those gifts would remain long after the day was done, ready to light every new chapter ahead."
            },
        ],
    }

    pages = story_map[key]
    return pages[:4] + [
        {
            "title": "A Keepsake Page",
            "text": dedication or f"This story is a small reminder that {child_name} is brave, loved, imaginative, and capable of beautiful things every single day."
        },
        {
            "title": "Made with Love",
            "text": f"Every page of this {theme.lower()} story carries the warmth of {parent_name}, the guidance of family, and the magic of a child who is ready for wonderful things."
        }
    ]


def _build_cover_title(child_name, theme):
    return f"{child_name}'s {theme.title()} Storybook"


def _svg_illustration(page_title: str, page_text: str, page_number: int, child_name: str, theme: str):
    filename = f"{_safe_slug(child_name)}-{_safe_slug(theme)}-page-{page_number}.svg"
    filepath = GENERATED_DIR / filename

    palette_map = {
        "space adventure": {
            "bg1": "#0f1734", "bg2": "#332f7a", "panel": "#f5f1ff", "accent": "#8fa7ff",
            "accent2": "#ffd36b", "accent3": "#7ee7ff", "ground": "#1d2450", "star": "#ffffff"
        },
        "jungle quest": {
            "bg1": "#0f5138", "bg2": "#60a76c", "panel": "#f7fff8", "accent": "#ffd166",
            "accent2": "#7ed957", "accent3": "#9de6c7", "ground": "#1c6b4a", "star": "#fef3c7"
        },
        "ocean discovery": {
            "bg1": "#0c4967", "bg2": "#3ab4d9", "panel": "#f3fcff", "accent": "#7ce7ff",
            "accent2": "#ffd58a", "accent3": "#75a8ff", "ground": "#0e6a8b", "star": "#e8fdff"
        },
        "princess fairytale": {
            "bg1": "#593179", "bg2": "#f0a8d8", "panel": "#fff8fc", "accent": "#ffd87a",
            "accent2": "#cfa8ff", "accent3": "#ffc7d8", "ground": "#7f4aa1", "star": "#fff6d9"
        },
        "bedtime magic": {
            "bg1": "#253464", "bg2": "#6d84d9", "panel": "#f8f9ff", "accent": "#fff1a6",
            "accent2": "#b5c5ff", "accent3": "#d4e2ff", "ground": "#32457b", "star": "#ffffff"
        },
        "superhero dream": {
            "bg1": "#182038", "bg2": "#4557c8", "panel": "#f7f8ff", "accent": "#ffcf6d",
            "accent2": "#ff7a7a", "accent3": "#7bdcff", "ground": "#253160", "star": "#ffffff"
        },
    }
    key = (theme or '').strip().lower()
    colors = palette_map.get(key, {
        "bg1": "#1e2147", "bg2": "#7e7df2", "panel": "#f8f8ff", "accent": "#ffd16a",
        "accent2": "#b8c0ff", "accent3": "#9ee7ff", "ground": "#2a2f63", "star": "#ffffff"
    })

    theme_scene = {
        "space adventure": f"""
  <circle cx='210' cy='190' r='4' fill='{colors['star']}'/><circle cx='310' cy='260' r='6' fill='{colors['star']}' opacity='0.9'/>
  <circle cx='910' cy='160' r='5' fill='{colors['star']}'/><circle cx='1020' cy='290' r='4' fill='{colors['star']}' opacity='0.85'/>
  <circle cx='885' cy='275' r='120' fill='{colors['accent2']}' opacity='0.28'/>
  <path d='M100 960 C260 820, 410 810, 575 900 S900 1010, 1100 885 L1100 1360 L100 1360 Z' fill='{colors['ground']}'/>
  <ellipse cx='840' cy='520' rx='160' ry='90' fill='{colors['accent3']}' opacity='0.95'/>
  <ellipse cx='840' cy='520' rx='88' ry='34' fill='#c7f6ff'/><circle cx='840' cy='490' r='42' fill='{colors['panel']}'/>
  <path d='M360 760 C440 600, 665 575, 760 728' fill='none' stroke='{colors['accent']}' stroke-width='22' stroke-linecap='round'/>
  <circle cx='330' cy='610' r='58' fill='#ffd9bf'/><rect x='280' y='670' width='118' height='168' rx='48' fill='{colors['accent2']}'/>
  <path d='M308 710 C360 680, 405 680, 448 725' fill='none' stroke='{colors['accent']}' stroke-width='18' stroke-linecap='round'/>
""",
        "jungle quest": f"""
  <rect x='100' y='990' width='1000' height='370' fill='{colors['ground']}'/>
  <path d='M120 980 C210 860, 260 700, 245 440' stroke='{colors['accent2']}' stroke-width='24' fill='none' stroke-linecap='round'/>
  <path d='M1020 1000 C930 850, 885 700, 900 420' stroke='{colors['accent2']}' stroke-width='24' fill='none' stroke-linecap='round'/>
  <ellipse cx='225' cy='450' rx='96' ry='55' fill='{colors['accent3']}'/><ellipse cx='905' cy='430' rx='100' ry='58' fill='{colors['accent3']}'/>
  <ellipse cx='360' cy='500' rx='110' ry='64' fill='{colors['accent3']}' opacity='0.95'/><ellipse cx='780' cy='570' rx='120' ry='72' fill='{colors['accent3']}' opacity='0.92'/>
  <circle cx='575' cy='510' r='60' fill='#ffd9bf'/><rect x='520' y='575' width='118' height='182' rx='50' fill='{colors['accent']}'/>
  <path d='M510 790 C560 735, 610 735, 655 790' fill='none' stroke='#7c5230' stroke-width='16' stroke-linecap='round'/>
  <circle cx='820' cy='860' r='52' fill='#ffe8a5'/><circle cx='806' cy='847' r='10' fill='#3c3b2e'/><circle cx='836' cy='847' r='10' fill='#3c3b2e'/>
""",
        "ocean discovery": f"""
  <path d='M100 930 C210 900, 325 960, 430 930 S655 900, 770 940 S985 980, 1100 930 L1100 1360 L100 1360 Z' fill='{colors['ground']}'/>
  <path d='M100 820 C210 790, 325 850, 430 820 S655 790, 770 830 S985 870, 1100 820' fill='none' stroke='{colors['accent3']}' stroke-width='18' opacity='0.55'/>
  <circle cx='310' cy='510' r='58' fill='#ffd9bf'/><rect x='260' y='575' width='110' height='168' rx='48' fill='{colors['accent']}'/>
  <path d='M370 650 C475 600, 560 615, 668 705' fill='none' stroke='{colors['accent2']}' stroke-width='18' stroke-linecap='round'/>
  <path d='M675 705 C760 770, 838 792, 930 762' fill='none' stroke='{colors['accent2']}' stroke-width='18' stroke-linecap='round'/>
  <circle cx='905' cy='755' r='14' fill='#1f4f6a'/><path d='M920 760 L965 735 L965 785 Z' fill='{colors['accent2']}'/>
  <circle cx='815' cy='1080' r='38' fill='#ffb8a2'/><circle cx='910' cy='1135' r='30' fill='#ffd89c'/><circle cx='745' cy='1165' r='24' fill='#c7a8ff'/>
""",
        "princess fairytale": f"""
  <rect x='100' y='1030' width='1000' height='330' fill='{colors['ground']}'/>
  <rect x='760' y='450' width='210' height='580' rx='28' fill='{colors['accent2']}' opacity='0.95'/>
  <rect x='805' y='320' width='120' height='180' rx='22' fill='{colors['accent3']}'/>
  <polygon points='865,210 935,320 795,320' fill='{colors['accent']}'/>
  <rect x='250' y='590' width='122' height='240' rx='52' fill='{colors['accent3']}'/>
  <circle cx='310' cy='525' r='60' fill='#ffd9bf'/>
  <path d='M258 580 C288 525, 335 525, 362 580' fill='{colors['accent2']}'/>
  <path d='M372 760 C465 680, 560 680, 650 760' fill='none' stroke='{colors['accent']}' stroke-width='18' stroke-linecap='round'/>
  <circle cx='600' cy='352' r='26' fill='{colors['accent']}' opacity='0.8'/><circle cx='548' cy='398' r='12' fill='{colors['accent']}' opacity='0.65'/><circle cx='648' cy='415' r='10' fill='{colors['accent']}' opacity='0.65'/>
""",
        "bedtime magic": f"""
  <circle cx='895' cy='255' r='112' fill='{colors['accent']}' opacity='0.95'/>
  <path d='M100 1010 C210 930, 330 955, 445 1010 S670 1080, 780 1025 S1000 945, 1100 1000 L1100 1360 L100 1360 Z' fill='{colors['ground']}'/>
  <circle cx='250' cy='220' r='4' fill='{colors['star']}'/><circle cx='340' cy='300' r='5' fill='{colors['star']}'/><circle cx='980' cy='410' r='5' fill='{colors['star']}'/>
  <circle cx='390' cy='650' r='56' fill='#ffd9bf'/><rect x='330' y='710' width='122' height='172' rx='52' fill='{colors['accent2']}'/>
  <rect x='610' y='820' width='250' height='120' rx='36' fill='{colors['panel']}' opacity='0.96'/>
  <rect x='650' y='775' width='172' height='85' rx='28' fill='{colors['accent3']}' opacity='0.92'/>
  <path d='M470 720 C560 665, 635 665, 715 720' fill='none' stroke='{colors['accent']}' stroke-width='16' stroke-linecap='round'/>
""",
        "superhero dream": f"""
  <rect x='100' y='970' width='1000' height='390' fill='{colors['ground']}'/>
  <rect x='710' y='470' width='110' height='500' fill='#394679'/><rect x='850' y='350' width='140' height='620' fill='#5160a7'/><rect x='570' y='560' width='96' height='410' fill='#2f3b6d'/>
  <circle cx='340' cy='560' r='58' fill='#ffd9bf'/><rect x='285' y='625' width='118' height='178' rx='52' fill='{colors['accent2']}'/>
  <path d='M395 650 L495 610 L455 785 Z' fill='{colors['accent']}' opacity='0.96'/>
  <path d='M350 820 C430 730, 525 720, 640 760' fill='none' stroke='{colors['accent3']}' stroke-width='18' stroke-linecap='round'/>
  <circle cx='930' cy='235' r='78' fill='{colors['accent']}' opacity='0.26'/>
""",
    }.get(key, f"""
  <path d='M100 1010 C230 905, 390 940, 520 1010 S820 1080, 1100 980 L1100 1360 L100 1360 Z' fill='{colors['ground']}'/>
  <circle cx='340' cy='585' r='58' fill='#ffd9bf'/><rect x='286' y='650' width='116' height='176' rx='50' fill='{colors['accent2']}'/>
  <circle cx='830' cy='355' r='94' fill='{colors['accent']}' opacity='0.35'/>
  <path d='M390 770 C500 665, 610 665, 735 780' fill='none' stroke='{colors['accent3']}' stroke-width='18' stroke-linecap='round'/>
""")

    svg = f"""<svg xmlns='http://www.w3.org/2000/svg' width='1200' height='1600' viewBox='0 0 1200 1600'>
  <defs>
    <linearGradient id='bg' x1='0' y1='0' x2='1' y2='1'>
      <stop offset='0%' stop-color='{colors['bg1']}'/>
      <stop offset='100%' stop-color='{colors['bg2']}'/>
    </linearGradient>
    <linearGradient id='paper' x1='0' y1='0' x2='1' y2='1'>
      <stop offset='0%' stop-color='{colors['panel']}'/>
      <stop offset='100%' stop-color='#ffffff'/>
    </linearGradient>
    <filter id='shadow' x='-20%' y='-20%' width='140%' height='140%'>
      <feDropShadow dx='0' dy='26' stdDeviation='28' flood-color='#0f1223' flood-opacity='0.18'/>
    </filter>
  </defs>
  <rect width='1200' height='1600' fill='url(#bg)'/>
  <circle cx='160' cy='180' r='120' fill='#ffffff' opacity='0.05'/>
  <circle cx='1030' cy='1320' r='150' fill='#ffffff' opacity='0.06'/>
  <rect x='82' y='82' width='1036' height='1436' rx='52' fill='url(#paper)' filter='url(#shadow)'/>
  <rect x='142' y='142' width='916' height='1022' rx='36' fill='#ffffff' opacity='0.2'/>
  <rect x='142' y='142' width='916' height='1022' rx='36' fill='url(#bg)'/>
  {theme_scene}
  <rect x='142' y='1208' width='916' height='220' rx='30' fill='#ffffff' opacity='0.94'/>
  <rect x='190' y='1260' width='340' height='18' rx='9' fill='{colors['accent2']}' opacity='0.45'/>
  <rect x='190' y='1300' width='700' height='16' rx='8' fill='{colors['accent3']}' opacity='0.28'/>
  <rect x='190' y='1338' width='640' height='16' rx='8' fill='{colors['accent3']}' opacity='0.2'/>
  <rect x='190' y='1376' width='560' height='16' rx='8' fill='{colors['accent3']}' opacity='0.16'/>
</svg>"""
    filepath.write_text(svg, encoding='utf-8')
    return f"generated/{filename}"


def _try_gemini_story(child_name, parent_name, relationship, theme, dedication):
    if not API_KEY:
        return None

    try:
        from google import genai
        client = genai.Client(api_key=API_KEY)

        prompt = f"""
You are creating a premium personalized children's storybook.

Create a JSON object only.
No markdown. No code fences.

Requirements:
- Child name: {child_name}
- Parent/guardian name: {parent_name}
- Relationship: {relationship}
- Theme: {theme}
- Dedication: {dedication or "None provided"}
- Audience age: 4 to 8
- Tone: warm, magical, emotional, simple, premium
- Story length: around 700 to 1000 words total
- Exactly 6 pages
- Each page needs:
  1. title
  2. text (100-170 words)
  3. illustration_prompt (vivid, premium, children's storybook style)
- End with family warmth and emotional closure

Required JSON shape:
{{
  "cover_title": "string",
  "summary": "string",
  "pages": [
    {{"title":"string","text":"string","illustration_prompt":"string"}}
  ]
}}
"""
        response = client.models.generate_content(
            model=os.getenv("GEMINI_TEXT_MODEL", "gemini-2.5-flash"),
            contents=prompt
        )
        raw = getattr(response, "text", "") or ""
        cleaned = raw.strip()
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.I | re.S).strip()
        data = json.loads(cleaned)

        if not isinstance(data, dict) or "pages" not in data or len(data["pages"]) != 6:
            return None

        return data
    except Exception:
        return None


def generate_story_package(child_name, parent_name, relationship, theme, dedication=""):
    gemini_data = _try_gemini_story(child_name, parent_name, relationship, theme, dedication)

    if gemini_data:
        pages = gemini_data["pages"]
        cover_title = gemini_data.get("cover_title") or _build_cover_title(child_name, theme)
        summary = gemini_data.get("summary") or f"A magical {theme.lower()} story for {child_name}."
    else:
        pages = _fallback_pages(child_name, parent_name, relationship, theme, dedication)
        cover_title = _build_cover_title(child_name, theme)
        summary = f"A richer personalized {theme.lower()} adventure where {child_name} discovers courage, kindness, wonder, and family warmth."

    enhanced_pages = []
    for idx, page in enumerate(pages, start=1):
        illustration_prompt = page.get("illustration_prompt") or (
            f"Premium children's storybook illustration of {child_name} in a {theme.lower()} scene, "
            f"elegant composition, soft cinematic light, refined pastel palette, expressive faces, magical detail, page {idx}."
        )
        image_path = _svg_illustration(page["title"], page["text"], idx, child_name, theme)
        enhanced_pages.append({
            "page_number": idx,
            "title": page["title"],
            "text": page["text"],
            "illustration_prompt": illustration_prompt,
            "image_path": image_path
        })

    return {
        "cover_title": cover_title,
        "summary": summary,
        "pages": enhanced_pages
    }


# --- upgraded progressive storytelling patch ---
from difflib import SequenceMatcher


def _clamp_page_count(page_count):
    try:
        page_count = int(page_count)
    except Exception:
        page_count = 10
    return max(6, min(20, page_count))


def _theme_story_parts(theme: str):
    key = _theme_key(theme)
    data = {
        "space": {
            "place": "the starlit sky beyond the window",
            "goal": "restore the missing dream light to the far planets",
            "guide": "a tiny comet pilot named Luma",
            "item": "a silver star compass",
            "obstacle": "a drifting storm of sleeping meteors",
            "villain": "the Shadow of Silence that steals songs from the stars",
            "celebration": "a sky festival of constellations and glowing moon ribbons",
            "home": "their warm home beneath the night sky",
            "nouns": ["Star", "Comet", "Nebula", "Moon", "Galaxy", "Orbit", "Aurora", "Sky"]
        },
        "jungle": {
            "place": "the emerald jungle at the edge of dawn",
            "goal": "find the Rainbow Tree before the forest paths forget one another",
            "guide": "a bright parrot named Pico",
            "item": "a leaf map drawn in golden lines",
            "obstacle": "a roaring vine maze after the rain",
            "villain": "the Mist of Confusion that hides the right trail",
            "celebration": "a lantern dance under giant flowers and fireflies",
            "home": "home with muddy shoes and a shining smile",
            "nouns": ["Leaf", "Trail", "Parrot", "River", "Tree", "Jungle", "Bloom", "Sun"]
        },
        "ocean": {
            "place": "the glowing ocean below the silver shore",
            "goal": "return the Pearl of Courage to the coral kingdom",
            "guide": "a clever seahorse named Nilo",
            "item": "a whispering shell map",
            "obstacle": "a maze of swirling blue currents",
            "villain": "the Deep Hush that turns brave hearts uncertain",
            "celebration": "a coral parade with dolphins, lantern fish, and music bubbles",
            "home": "the peaceful shore where the waves speak softly",
            "nouns": ["Pearl", "Coral", "Wave", "Lagoon", "Shell", "Tide", "Seahorse", "Reef"]
        },
        "castle": {
            "place": "the dream castle beyond the silver gate",
            "goal": "wake the Heart Crown before the kingdom loses its joy",
            "guide": "a graceful fox page named Elio",
            "item": "a ribbon key tied with moon thread",
            "obstacle": "a hall of mirrors that answers only honest hearts",
            "villain": "the Quiet Gloom that dims every ballroom light",
            "celebration": "a royal garden evening lit by floating roses",
            "home": "home where the story becomes a treasured memory",
            "nouns": ["Crown", "Rose", "Castle", "Ribbon", "Garden", "Ballroom", "Moon", "Light"]
        },
        "bedtime": {
            "place": "the moonlit dream path above the clouds",
            "goal": "gather the missing goodnight lights before the sky grows too dark",
            "guide": "a sleepy star named Mimo",
            "item": "a lantern stitched from moonbeams",
            "obstacle": "a field of drifting clouds that keep changing shape",
            "villain": "the Yawning Fog that hides every cozy path",
            "celebration": "a soft sky concert of stars and glowing pillows",
            "home": "bed under a blanket full of peace",
            "nouns": ["Moon", "Lantern", "Cloud", "Dream", "Star", "Blanket", "Night", "Glow"]
        },
        "hero": {
            "place": "the bright city where kindness is a real superpower",
            "goal": "bring back the city glow before fear spreads through every street",
            "guide": "a fast little helper drone named Zip",
            "item": "a kindness badge that shines when choices are brave",
            "obstacle": "a blackout across the tallest towers",
            "villain": "Captain Gloom who feeds on panic and doubt",
            "celebration": "a rooftop celebration with lights across the skyline",
            "home": "home after a day of heroic choices",
            "nouns": ["Hero", "Glow", "Skyline", "Badge", "City", "Rescue", "Light", "Tower"]
        },
        "generic": {
            "place": "a magical path filled with wonder",
            "goal": "complete the journey and protect its hidden joy",
            "guide": "a friendly little guide named Lumi",
            "item": "a map that shines with gentle light",
            "obstacle": "a twisting road that tests patience and courage",
            "villain": "the Dull Shadow that tries to stop brave hearts",
            "celebration": "a joyful festival of light and music",
            "home": "home with a story worth remembering",
            "nouns": ["Story", "Wonder", "Light", "Path", "Friend", "Magic", "Heart", "Journey"]
        },
    }
    return data.get(key, data['generic'])


_BEATS = [
    ("Invitation", "A surprising invitation arrives and the world opens wider."),
    ("First Step", "The child chooses courage and enters the magical place."),
    ("Guide", "A helpful guide explains the mission and raises the stakes."),
    ("Clue", "The first clue appears and points toward a larger mystery."),
    ("Threshold", "The child crosses into a new area where nothing feels ordinary anymore."),
    ("Friendship", "A new friend shares a secret and deepens the journey."),
    ("Puzzle", "A puzzle must be solved with patience, not speed."),
    ("Obstacle", "A real obstacle blocks the path and tests confidence."),
    ("Recovery", "The child regains hope by remembering family love and guidance."),
    ("Hidden Place", "A hidden place reveals a stronger clue."),
    ("Rising Danger", "The danger grows and the mission becomes urgent."),
    ("Choice", "A meaningful choice reveals the child's values."),
    ("Loss", "Something seems lost and the adventure feels uncertain."),
    ("Resolve", "The child decides to keep going with a braver heart."),
    ("Climax Gate", "The final path opens toward the hardest challenge."),
    ("Climax", "The child faces the greatest challenge directly."),
    ("Victory", "The mission succeeds and light returns."),
    ("Reveal", "A beautiful truth about courage, kindness, or love is revealed."),
    ("Celebration", "The world celebrates and the child is honored."),
    ("Homecoming", "The child returns home, changed by the journey and held by love."),
]


def _pick_beats(page_count: int):
    page_count = _clamp_page_count(page_count)
    idxs = []
    if page_count == 1:
        idxs = [0]
    else:
        for i in range(page_count):
            idx = round(i * (len(_BEATS) - 1) / (page_count - 1))
            idxs.append(idx)
    cleaned = []
    last = -1
    for idx in idxs:
        idx = max(idx, last + 1)
        idx = min(idx, len(_BEATS) - 1)
        cleaned.append(idx)
        last = idx
    for i in range(len(cleaned) - 2, -1, -1):
        cleaned[i] = min(cleaned[i], cleaned[i + 1] - 1)
    return [_BEATS[i] for i in cleaned]


def _page_title(theme: str, page_num: int, beat_name: str):
    nouns = _theme_story_parts(theme)["nouns"]
    left = nouns[(page_num - 1) % len(nouns)]
    right = nouns[(page_num + 2) % len(nouns)]
    variants = {
        "Invitation": f"The {left} Invitation",
        "First Step": f"The First {left} Step",
        "Guide": f"Meeting the {left} Guide",
        "Clue": f"The Hidden {left} Clue",
        "Threshold": f"Beyond the {left} Gate",
        "Friendship": f"A Friend of {left} and {right}",
        "Puzzle": f"The {left} Puzzle",
        "Obstacle": f"The {left} Storm",
        "Recovery": f"The Heart of {left}",
        "Hidden Place": f"The Secret {left} Place",
        "Rising Danger": f"When the {left} Grew Dark",
        "Choice": f"The Brave {left} Choice",
        "Loss": f"The Missing {left}",
        "Resolve": f"The Return of {left}",
        "Climax Gate": f"At the {left} Gate",
        "Climax": f"The Great {left} Moment",
        "Victory": f"The {left} Returns",
        "Reveal": f"The Truth of the {left}",
        "Celebration": f"The {left} Celebration",
        "Homecoming": f"Home with {left} Light",
    }
    return variants.get(beat_name, f"{left} {right}")


def _compose_page_text(page_num, total_pages, beat_name, child_name, parent_name, relationship, theme, dedication):
    t = _theme_story_parts(theme)
    rel = relationship.lower()
    opening_templates = {
        "Invitation": f"One gentle day, {child_name} noticed something unusual near {t['place']}. It was not loud or frightening. It was the kind of wonder that makes a heart lean closer.",
        "First Step": f"Instead of standing still, {child_name} chose to move forward. That first step changed everything.",
        "Guide": f"Before long, {child_name} met {t['guide']}, who knew the hidden rules of this magical world.",
        "Clue": f"The next page of the adventure began when {child_name} discovered {t['item']} pointing in a new direction.",
        "Threshold": f"Crossing deeper into the journey, {child_name} realized this was no small outing anymore.",
        "Friendship": f"As the path opened wider, friendship became just as important as bravery.",
        "Puzzle": f"Soon the journey paused at a challenge that could not be solved by rushing.",
        "Obstacle": f"For the first time, the path truly fought back.",
        "Recovery": f"Even after a difficult moment, the story did not stop. It softened, breathed, and offered a chance to begin again with more courage.",
        "Hidden Place": f"Beyond the obvious trail, a secret place revealed itself only to careful eyes.",
        "Rising Danger": f"By now the adventure had grown serious, and the danger could no longer be ignored.",
        "Choice": f"In the middle of pressure and uncertainty, {child_name} reached a moment that demanded a true choice.",
        "Loss": f"Then came the hardest surprise so far: something important seemed to slip away.",
        "Resolve": f"But the story did not end there. Deep inside, {child_name} found a steadier kind of strength.",
        "Climax Gate": f"At last, the final path came into view, glowing with challenge and promise.",
        "Climax": f"Everything the journey had taught {child_name} now mattered at once.",
        "Victory": f"The turning point arrived in a burst of courage, calm thinking, and heart.",
        "Reveal": f"When the danger finally lifted, the journey offered one last beautiful truth.",
        "Celebration": f"Soon joy spread through the whole world of the story.",
        "Homecoming": f"When the adventure was complete, {child_name} returned to {t['home']} carrying more than memories.",
    }
    middle = {
        "Invitation": f"A sign appeared that hinted at a mission: {t['goal']}. Remembering the love and encouragement of {parent_name}, the caring {rel}, {child_name} listened instead of turning away.",
        "First Step": f"The air changed, the colors deepened, and {t['guide']} appeared to explain that only a brave and kind child could help {t['goal']}. Page by page, the journey would become bigger.",
        "Guide": f"This new friend spoke about {t['villain']} and the trouble it had caused. The mission would not be won through force alone. It would need patience, good choices, and a warm heart.",
        "Clue": f"The clue led toward a mystery connected to {t['obstacle']}. Instead of repeating old steps, the path opened into a new direction with fresh details, fresh questions, and a stronger reason to continue.",
        "Threshold": f"On this part of the journey, ordinary worries faded and purpose took over. {child_name} understood that every next page had to move the story forward toward the answer.",
        "Friendship": f"A new companion shared a secret about the world ahead, and the adventure grew richer. Together they learned that trust can unlock paths that fear keeps closed.",
        "Puzzle": f"The puzzle demanded observation and clever thinking. By slowing down and paying attention, {child_name} found meaning hidden inside small details that others might have missed.",
        "Obstacle": f"Here {t['obstacle']} stood in the way. The challenge was real, but so was the lesson: courage is not the absence of fear, but the choice to keep moving with care.",
        "Recovery": f"Thinking of the steady guidance always given by {parent_name}, {child_name} gathered hope again. That memory did not solve the journey alone, but it helped the next brave step happen.",
        "Hidden Place": f"Inside that hidden place was a stronger clue than before. It revealed how the mission, the guide, and the growing danger were all connected.",
        "Rising Danger": f"The pressure increased because {t['villain']} was close. The world around {child_name} seemed dimmer, faster, and more uncertain, which made calm choices even more important.",
        "Choice": f"The easiest path would have protected only one small moment. The harder path could protect everyone. {child_name} chose the harder path, and the story deepened because of it.",
        "Loss": f"For a while, it seemed the mission might fail. The clue was gone, the way forward blurred, and even the magical world felt very quiet. Yet the story still held one more chance.",
        "Resolve": f"Instead of giving up, {child_name} listened closely, trusted what had been learned, and stepped ahead with a stronger heart than at the beginning of the book.",
        "Climax Gate": f"Everything pointed toward the final encounter with {t['villain']}. The mission, {t['item']}, and every lesson from earlier pages now came together.",
        "Climax": f"At the heart of the challenge, {child_name} faced {t['villain']} and answered darkness with courage, kindness, and clear purpose rather than anger.",
        "Victory": f"That brave choice restored what had been missing. The world brightened, the mission succeeded, and the long story finally turned toward joy.",
        "Reveal": f"The journey revealed that the true treasure was not only the object or the mission. It was the brave, patient, loving person {child_name} had become.",
        "Celebration": f"There was music, color, and wonder everywhere: {t['celebration']}. Friends gathered with gratitude, and every earlier challenge felt meaningful now.",
        "Homecoming": f"Back home, the adventure settled into the heart like a treasure. {dedication or f'{parent_name} welcomed {child_name} with a proud smile and a loving reminder that the best stories are built from courage, kindness, and family.'}",
    }
    closer = {
        "Invitation": f"That was how the long story truly began on page {page_num} of {total_pages}.",
        "First Step": f"From here, the book would keep unfolding in bigger and more exciting ways.",
        "Guide": f"The mission was now clear, and the next pages could not stay the same.",
        "Clue": f"With a real clue in hand, the adventure finally felt alive and moving.",
        "Threshold": f"There was no turning back now, only discovery.",
        "Friendship": f"The story felt larger, warmer, and more alive than before.",
        "Puzzle": f"The answer opened the next part of the path.",
        "Obstacle": f"Passing through it made {child_name} stronger for what was still ahead.",
        "Recovery": f"Hope returned, and the next pages were ready to grow again.",
        "Hidden Place": f"The mystery was no longer a simple adventure. It had become a true quest.",
        "Rising Danger": f"Now the final part of the story could be felt approaching.",
        "Choice": f"That decision changed not just the path, but the meaning of the whole book.",
        "Loss": f"This low moment prepared the heart for a greater rise.",
        "Resolve": f"The ending was still far away, but courage had become steadier and wiser.",
        "Climax Gate": f"The next step would decide how the story ended.",
        "Climax": f"This was the page where bravery became action.",
        "Victory": f"At last, the story moved from struggle into light.",
        "Reveal": f"That truth would stay with {child_name} long after the last page.",
        "Celebration": f"The adventure had earned its beautiful ending.",
        "Homecoming": f"And that is why this story could end with peace, wonder, and love.",
    }
    return " ".join([opening_templates[beat_name], middle[beat_name], closer[beat_name]])


def _build_progressive_story(child_name, parent_name, relationship, theme, dedication, page_count):
    total = _clamp_page_count(page_count)
    beats = _pick_beats(total)
    pages = []
    for idx, (beat_name, _beat_desc) in enumerate(beats, start=1):
        title = _page_title(theme, idx, beat_name)
        text = _compose_page_text(idx, total, beat_name, child_name, parent_name, relationship, theme, dedication)
        illustration_prompt = (
            f"Premium children's storybook illustration for page {idx} of {total}. "
            f"Theme: {theme}. Main child character: {child_name}. "
            f"Scene title: {title}. Show a distinct story moment that clearly moves the plot forward, "
            f"elegant cinematic composition, expressive character, polished cartoon style, rich detail, warm lighting."
        )
        pages.append({"title": title, "text": text, "illustration_prompt": illustration_prompt})
    return pages


def _story_has_repetition(pages):
    texts = [re.sub(r'\s+', ' ', (p.get('text') or '').strip().lower()) for p in pages]
    if len(texts) < 2:
        return False
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            ratio = SequenceMatcher(None, texts[i], texts[j]).ratio()
            if ratio > 0.72:
                return True
    starts = [' '.join(t.split()[:18]) for t in texts]
    return len(set(starts)) < len(starts)


def _try_gemini_story(child_name, parent_name, relationship, theme, dedication, page_count=10):
    if not API_KEY:
        return None
    page_count = _clamp_page_count(page_count)
    try:
        from google import genai
        client = genai.Client(api_key=API_KEY)
        prompt = f"""
You are creating a premium personalized children's storybook.
Return JSON only. No markdown. No code fences.

Inputs:
- Child name: {child_name}
- Parent/guardian name: {parent_name}
- Relationship: {relationship}
- Theme: {theme}
- Dedication: {dedication or 'None provided'}
- Audience age: 4 to 8
- Total pages: {page_count}

Story rules:
- Exactly {page_count} pages.
- The story must CONTINUE page by page and feel like one long adventure.
- Never repeat the same sentence pattern, same clue, same explanation, or same emotional beat on multiple pages.
- Every page must introduce a new development: clue, obstacle, friend, setting change, choice, setback, discovery, climax, resolution, or celebration.
- Page 1 should begin the adventure. Final page should end with emotional closure and family warmth.
- Use simple language, but make the plot feel rich, large, and progressive.
- No repetitive phrases like 'the journey opened with a fresh surprise' or 'this changed the adventure from a simple beginning into a real quest'.
- Each page text should be 85 to 140 words.
- The text must be story prose only.
- Do not include labels or meta text such as 'Page 1', 'Story:', 'Text:', 'Illustration prompt:', 'Scene:', or notes for the image model.
- Do not mention that this is a page, illustration, prompt, or storybook page inside the text.
- Each page needs title, text, illustration_prompt.

Required JSON shape:
{{
  "cover_title": "string",
  "summary": "string",
  "pages": [
    {{"title":"string","text":"string","illustration_prompt":"string"}}
  ]
}}
"""
        response = client.models.generate_content(model=os.getenv("GEMINI_TEXT_MODEL", "gemini-2.5-flash"), contents=prompt)
        raw = getattr(response, "text", "") or ""
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.I | re.S).strip()
        data = json.loads(cleaned)
        if not isinstance(data, dict) or "pages" not in data or len(data["pages"]) != page_count:
            return None
        if _story_has_repetition(data["pages"]):
            return None
        return data
    except Exception:
        return None


def generate_story_package(child_name, parent_name, relationship, theme, dedication="", page_count=10):
    page_count = _clamp_page_count(page_count)
    gemini_data = _try_gemini_story(child_name, parent_name, relationship, theme, dedication, page_count)

    if gemini_data and not _story_has_repetition(gemini_data.get("pages", [])):
        pages = gemini_data["pages"]
        cover_title = gemini_data.get("cover_title") or _build_cover_title(child_name, theme)
        summary = gemini_data.get("summary") or f"A magical {theme.lower()} story for {child_name}."
    else:
        pages = _build_progressive_story(child_name, parent_name, relationship, theme, dedication, page_count)
        cover_title = _build_cover_title(child_name, theme)
        summary = f"A longer personalized {theme.lower()} adventure with {page_count} progressive pages, stronger plot movement, and a warm emotional ending for {child_name}."

    enhanced_pages = []
    for idx, page in enumerate(pages, start=1):
        illustration_prompt = page.get("illustration_prompt") or (
            f"Premium children's storybook illustration of {child_name} in a {theme.lower()} scene, "
            f"elegant composition, soft cinematic light, refined palette, expressive faces, magical detail, page {idx} of {page_count}."
        )
        image_path = _svg_illustration(page["title"], page["text"], idx, child_name, theme)
        enhanced_pages.append({
            "page_number": idx,
            "title": page["title"],
            "text": page["text"],
            "illustration_prompt": illustration_prompt,
            "image_path": image_path
        })

    return {
        "cover_title": cover_title,
        "summary": summary,
        "page_count": page_count,
        "pages": enhanced_pages
    }
