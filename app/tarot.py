"""The 78-card tarot deck, an affirmation for each card, and the daily draw."""
import datetime
import secrets

MAJORS = [
    ("The Fool", "0", "New beginnings, trust and a leap into the unknown. Step forward with an open heart."),
    ("The Magician", "I", "Focus and will. You already hold every tool you need; use them with intention."),
    ("The High Priestess", "II", "Intuition and quiet knowing. Listen to what lies beneath the surface."),
    ("The Empress", "III", "Abundance, nurture and creation. Tend to what you love and let it grow."),
    ("The Emperor", "IV", "Structure and steady leadership. Build firm foundations and hold your ground."),
    ("The Hierophant", "V", "Tradition and guidance. Wisdom passed down has something to teach you today."),
    ("The Lovers", "VI", "Choice, union and alignment. Choose with your values, not only your wants."),
    ("The Chariot", "VII", "Willpower and direction. Gather opposing forces and move forward with purpose."),
    ("Strength", "VIII", "Gentle courage. Patience and compassion will tame what force cannot."),
    ("The Hermit", "IX", "Solitude and inner light. Step back and seek your own answers."),
    ("Wheel of Fortune", "X", "Cycles and change. The wheel turns; meet what comes with grace."),
    ("Justice", "XI", "Truth and fairness. Actions return to their source; choose honestly."),
    ("The Hanged Man", "XII", "Pause and surrender. A new view comes when you stop pushing."),
    ("Death", "XIII", "Endings that make room. Let something close so something new can begin."),
    ("Temperance", "XIV", "Balance and patience. Blend, soften and find the middle way."),
    ("The Devil", "XV", "Attachment and shadow. Notice what binds you; the chains are looser than they seem."),
    ("The Tower", "XVI", "Sudden change and revelation. What falls away was not built to last."),
    ("The Star", "XVII", "Hope and healing. After the storm, renewal and quiet faith."),
    ("The Moon", "XVIII", "Dreams, illusion and the unknown. Trust your intuition through the fog."),
    ("The Sun", "XIX", "Joy, warmth and clarity. Let yourself be seen and celebrated."),
    ("Judgement", "XX", "Awakening and calling. Rise to the version of yourself that is calling you."),
    ("The World", "XXI", "Completion and wholeness. A chapter closes; honour how far you have come."),
]

SUITS = {
    "Wands": ("fire", "passion, creativity and drive"),
    "Cups": ("water", "emotions, love and relationships"),
    "Swords": ("air", "thoughts, truth and conflict"),
    "Pentacles": ("earth", "work, money and the body"),
}
RANKS = [
    ("Ace", "a fresh spark and new potential in"),
    ("Two", "a choice or partnership to balance in"),
    ("Three", "growth and early results in"),
    ("Four", "stability, rest or holding on in"),
    ("Five", "challenge and friction around"),
    ("Six", "harmony returning, and give and take, in"),
    ("Seven", "testing your resolve in"),
    ("Eight", "movement, effort and learning in"),
    ("Nine", "near-fulfilment, with lessons, in"),
    ("Ten", "completion, and its weight, in"),
    ("Page", "curious, youthful news about"),
    ("Knight", "bold action and pursuit in"),
    ("Queen", "mature, nurturing mastery of"),
    ("King", "steady authority over"),
]


# Affirmations, one per card, in deck order.
MAJOR_AFFIRMATIONS = [
    "I trust the path that opens beneath my feet.",
    "I have everything I need to create what I desire.",
    "My inner voice is wise, and I listen to it.",
    "I nurture what I love, and it grows.",
    "I build my life on steady, solid ground.",
    "I honour the wisdom that came before me.",
    "I choose with my heart and my values as one.",
    "I move forward with purpose and resolve.",
    "My gentleness is my strength.",
    "In stillness, I find my own light.",
    "I flow with life's turning, trusting what comes.",
    "I act with honesty, and truth returns to me.",
    "When I pause, I see what I could not see before.",
    "I release what has ended and welcome what begins.",
    "I find balance, one patient step at a time.",
    "I free myself from what no longer serves me.",
    "What falls away makes room for what is true.",
    "Hope lives in me, and I am healing.",
    "I trust my intuition, even in the fog.",
    "I let myself shine and be seen.",
    "I answer the call of who I am becoming.",
    "I honour how far I have come; I am whole.",
]

MINOR_AFFIRMATIONS = {
    "Wands": [
        "A new fire is lit in me, and I follow it.",
        "I plan boldly and trust the world is open to me.",
        "My efforts are taking root and reaching outward.",
        "I celebrate the home and joy I have built.",
        "I meet friction with calm and keep my spark.",
        "I accept recognition with grace; I have earned it.",
        "I stand my ground with confidence.",
        "Things are moving swiftly, and I move with them.",
        "I am resilient, and my strength runs deep.",
        "I set down what is not mine to carry.",
        "I greet new ideas with curiosity and courage.",
        "I chase my passions with energy and heart.",
        "I am warm, confident and magnetic.",
        "I lead with vision and inspire those around me.",
    ],
    "Cups": [
        "My heart is open, and love flows in.",
        "I welcome connections that honour who I am.",
        "I celebrate friendship and shared joy.",
        "I notice the gifts already offered to me.",
        "I grieve gently and turn towards what remains.",
        "I hold my sweetest memories with kindness.",
        "I choose clearly among my dreams.",
        "I have the courage to walk away from what is empty.",
        "I am grateful, and my wishes are heard.",
        "My heart is at home, and I am loved.",
        "I let my feelings speak in creative ways.",
        "I follow my heart with romance and grace.",
        "I am compassionate, with myself first.",
        "I stay calm and kind when emotions run high.",
    ],
    "Swords": [
        "My mind is clear, and I see the truth.",
        "I give myself time before I decide.",
        "I let my heart heal at its own pace.",
        "I rest, and in rest I recover my strength.",
        "I choose peace over being right.",
        "I am moving towards calmer waters.",
        "I act with honesty and good sense.",
        "The bindings I feel are looser than they seem.",
        "My worries are thoughts, not facts.",
        "This ending clears the way for a new dawn.",
        "I am curious and eager to learn.",
        "I speak my truth clearly and act with focus.",
        "I set boundaries with clarity and care.",
        "I lead with fairness and a clear mind.",
    ],
    "Pentacles": [
        "A new opportunity for abundance is coming to me.",
        "I balance my priorities with ease.",
        "My skills are valued, and I work well with others.",
        "I feel secure, and I share from that security.",
        "Help is near, and I am open to receiving it.",
        "I give and receive generously.",
        "My patience is growing something lasting.",
        "I take pride in steady, careful work.",
        "I enjoy the comfort I have created for myself.",
        "I am building a legacy of lasting value.",
        "I am a willing student of my own growth.",
        "Slow, steady effort carries me forward.",
        "I nurture my home, body and resources with care.",
        "I am abundant, grounded and secure.",
    ],
}


def deck():
    cards = [{"name": n, "numeral": num, "meaning": m, "arcana": "Major Arcana", "affirmation": a}
             for (n, num, m), a in zip(MAJORS, MAJOR_AFFIRMATIONS)]
    for suit, (element, theme) in SUITS.items():
        for rank, phrase in RANKS:
            cards.append({
                "name": f"{rank} of {suit}",
                "numeral": rank if rank in {"Page", "Knight", "Queen", "King", "Ace"} else str(RANKS.index((rank, phrase)) + 1),
                "meaning": f"This card speaks of {phrase} {theme}. Notice where the element of {element} is moving in your life today.",
                "arcana": f"Minor Arcana · {suit}",
                "affirmation": MINOR_AFFIRMATIONS[suit][RANKS.index((rank, phrase))],
            })
    return cards


DECK = deck()


def today_ist() -> datetime.date:
    """The daily card resets at midnight in India."""
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)).date()


def random_index() -> int:
    """A fair draw from the full deck."""
    return secrets.randbelow(len(DECK))


def card(idx: int, day: datetime.date) -> dict:
    return {**DECK[idx], "index": idx, "date": day}
