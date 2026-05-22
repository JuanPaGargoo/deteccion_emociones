"""Paleta de colores del dashboard. Estilo dark profesional."""

# Fondos
BG_DARK = "#0F1419"
BG_PANEL = "#1A1F2E"
BG_PANEL_LIGHT = "#252B3D"
BG_CARD = "#1E2433"

# Bordes y separadores
BORDER = "#2A3142"
BORDER_LIGHT = "#3A4356"

# Texto
TEXT_PRIMARY = "#FFFFFF"
TEXT_SECONDARY = "#94A3B8"
TEXT_MUTED = "#64748B"

# Accent
TEAL = "#3BD4AE"
TEAL_DIM = "#2A9D82"
CORAL = "#FF6B7A"
PURPLE = "#A78BFA"
BLUE = "#60A5FA"
PINK = "#F472B6"
YELLOW = "#FCD34D"
ORANGE = "#FB923C"
GREEN = "#34D399"
RED = "#EF4444"

# Mapeo de emocion -> color (Ekman + neutral)
COLOR_EMOCION = {
    "Enojo": CORAL,
    "Asco": PURPLE,
    "Miedo": "#A78BFA",
    "Alegria": TEAL,
    "Tristeza": BLUE,
    "Sorpresa": YELLOW,
    "Neutral": "#94A3B8",
}

ICONO_EMOCION = {
    "Enojo": "\U0001F620",       # angry
    "Asco": "\U0001F922",        # nauseated
    "Miedo": "\U0001F628",       # fearful
    "Alegria": "\U0001F60A",     # smiling
    "Tristeza": "\U0001F622",    # crying
    "Sorpresa": "\U0001F632",    # astonished
    "Neutral": "\U0001F610",     # neutral face
}
