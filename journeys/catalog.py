"""Curated illustrative travel catalogue. Costs and timings are demo estimates."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Destination:
    slug: str
    name: str
    country: str
    region: str
    description: str
    image: str
    daily: int
    temperature: str
    places: tuple
    season: str = "Spring and autumn"
    ideal_days: int = 3
    tip: str = "Leave time between activities for local travel, meals and unexpected discoveries."
    wiki_title: str = ""


DESTINATIONS = (
    Destination("dolomites", "The Dolomites", "Italy", "Europe", "Alpine lakes, dramatic peaks and quiet mountain villages.", "dolomites", 85, "8–19°C", (
        ("Lago di Braies", "nature", 0, 120, 46.69, 12.09, True),
        ("Cortina old town", "culture", 0, 90, 46.54, 12.14, True),
        ("Tre Cime trail", "adventure", 30, 180, 46.62, 12.30, False),
        ("Local alpine lunch", "food", 25, 60, 46.60, 12.20, True),
        ("Lake Misurina", "nature", 0, 90, 46.58, 12.25, True),
        ("Falzarego cable car", "adventure", 35, 120, 46.52, 12.01, False),
        ("San Candido village", "culture", 10, 90, 46.73, 12.28, True),
        ("Val Gardena cafe", "food", 15, 60, 46.56, 11.72, True),
    )),
    Destination("kyoto", "Kyoto", "Japan", "Asia", "Timeless gardens, hillside shrines and intimate backstreets.", "kyoto", 65, "10–24°C", (
        ("Fushimi Inari", "culture", 0, 120, 34.97, 135.77, False),
        ("Nishiki Market", "food", 20, 90, 35.00, 135.76, True),
        ("Arashiyama grove", "nature", 0, 90, 35.01, 135.67, True),
        ("Kiyomizu area", "culture", 5, 120, 34.99, 135.78, False),
        ("Philosopher’s Path", "nature", 0, 90, 35.02, 135.79, True),
        ("Tea experience", "food", 25, 60, 35.01, 135.76, True),
        ("Kurama foothills", "adventure", 15, 180, 35.12, 135.77, False),
        ("Kyoto railway museum", "culture", 12, 120, 34.99, 135.74, True),
    )),
    Destination("hunza", "Hunza Valley", "Pakistan", "Asia", "Ancient forts, terraced orchards and the mighty Karakoram.", "hunza", 32, "6–20°C", (
        ("Baltit Fort", "culture", 6, 90, 36.32, 74.67, False),
        ("Attabad Lake", "nature", 12, 120, 36.31, 74.84, True),
        ("Karimabad bazaar", "food", 8, 90, 36.32, 74.67, True),
        ("Altit village", "culture", 5, 120, 36.32, 74.69, False),
        ("Passu viewpoint", "nature", 0, 90, 36.47, 74.90, True),
        ("Hussaini walking bridge", "adventure", 4, 90, 36.42, 74.88, False),
        ("Local apricot cafe", "food", 6, 60, 36.32, 74.66, True),
        ("Eagle’s Nest viewpoint", "nature", 5, 90, 36.34, 74.69, True),
    )),
    Destination("lisbon", "Lisbon", "Portugal", "Europe", "Sunlit tiled streets, ocean breezes and neighborhood cafés.", "lisbon", 55, "14–25°C", (
        ("Belém waterfront", "nature", 0, 90, 38.69, -9.20, True),
        ("National Tile Museum", "culture", 10, 120, 38.72, -9.11, True),
        ("Pastel de nata tasting", "food", 6, 60, 38.70, -9.20, True),
        ("Alfama walk", "culture", 0, 90, 38.71, -9.13, False),
        ("Oceanário", "nature", 25, 120, 38.76, -9.09, True),
        ("Sintra woodland", "adventure", 15, 180, 38.79, -9.39, False),
        ("Time Out Market", "food", 18, 90, 38.71, -9.15, True),
        ("Gulbenkian gardens", "nature", 0, 90, 38.74, -9.15, True),
    )),
)
from .catalog_extra import EXTRA_DESTINATIONS

DESTINATIONS += tuple(Destination(*row) for row in EXTRA_DESTINATIONS)
CATALOG = {destination.slug: destination for destination in DESTINATIONS}
REGIONS = tuple(sorted({destination.region for destination in DESTINATIONS}))
INTERESTS = [("balanced", "A bit of everything"), ("nature", "Nature & scenery"), ("culture", "Culture & history"), ("food", "Food & local life"), ("adventure", "Outdoor adventure")]
