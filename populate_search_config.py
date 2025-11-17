from database_manager import DatabaseManager
from search_config_repository import SearchConfigRepository

db = DatabaseManager("C:/vientedbot/vinted_bot/vinted_data.db")  # <-- change si ton fichier est différent
repo = SearchConfigRepository(db)

user_id = 1  # Utilisateur principal

search_urls = [
    # --- High value / resellable ---
    "https://www.vinted.fr/vetements?search_text=airpods",
    "https://www.vinted.fr/vetements?search_text=casque",
    "https://www.vinted.fr/vetements?search_text=beats",
    "https://www.vinted.fr/vetements?search_text=clavier%20gaming",
    "https://www.vinted.fr/vetements?search_text=souris%20gaming",
    "https://www.vinted.fr/vetements?search_text=manette%20ps4",
    "https://www.vinted.fr/vetements?search_text=manette%20xbox",
    "https://www.vinted.fr/vetements?search_text=ps4",
    "https://www.vinted.fr/vetements?search_text=nintendo%20switch",
    "https://www.vinted.fr/vetements?search_text=ssd",
    "https://www.vinted.fr/vetements?search_text=raspberry%20pi",

    # --- Sneakers ---
    "https://www.vinted.fr/vetements?search_text=nike%20air%20force",
    "https://www.vinted.fr/vetements?search_text=nike%20dunk",
    "https://www.vinted.fr/vetements?search_text=adidas%20samba",
    "https://www.vinted.fr/vetements?search_text=yeezy",
    "https://www.vinted.fr/vetements?search_text=new%20balance",
    "https://www.vinted.fr/vetements?search_text=dr%20martens",

    # --- Streetwear rentable ---
    "https://www.vinted.fr/vetements?search_text=carhartt",
    "https://www.vinted.fr/vetements?search_text=stussy",
    "https://www.vinted.fr/vetements?search_text=the%20north%20face",
    "https://www.vinted.fr/vetements?search_text=lacoste",
    "https://www.vinted.fr/vetements?search_text=fred%20perry",

    # --- Vêtements recherchés ---
    "https://www.vinted.fr/vetements?search_text=doudoune",
    "https://www.vinted.fr/vetements?search_text=parka",
    "https://www.vinted.fr/vetements?search_text=bomber",
    "https://www.vinted.fr/vetements?search_text=hoodie",
    "https://www.vinted.fr/vetements?search_text=robe",
    "https://www.vinted.fr/vetements?search_text=jogging%20nike",
    "https://www.vinted.fr/vetements?search_text=pantalon%20cargo",

    # --- Luxe (petits prix / gros gains) ---
    "https://www.vinted.fr/vetements?search_text=celine",
    "https://www.vinted.fr/vetements?search_text=gucci",
    "https://www.vinted.fr/vetements?search_text=prada",
    "https://www.vinted.fr/vetements?search_text=ysl",
    "https://www.vinted.fr/vetements?search_text=loewe",

    # --- Jeux / collection ---
    "https://www.vinted.fr/vetements?search_text=lego",
    "https://www.vinted.fr/vetements?search_text=lego%20rare",
    "https://www.vinted.fr/vetements?search_text=funko",
    "https://www.vinted.fr/vetements?search_text=playmobil",
    "https://www.vinted.fr/vetements?search_text=figurine%20manga",
    "https://www.vinted.fr/vetements?search_text=carte%20pokemon",

    # --- Tech récupérable ---
    "https://www.vinted.fr/vetements?search_text=routeur",
    "https://www.vinted.fr/vetements?search_text=webcam",
    "https://www.vinted.fr/vetements?search_text=ecran%20pc",
    "https://www.vinted.fr/vetements?search_text=mini%20pc",

    # --- Accessoires ---
    "https://www.vinted.fr/vetements?search_text=sacoche",
    "https://www.vinted.fr/vetements?search_text=eastpak",
    "https://www.vinted.fr/vetements?search_text=ceinture%20louis%20vuitton",

    # --- Produits maison (revendables) ---
    "https://www.vinted.fr/vetements?search_text=robot%20cuiseur",
    "https://www.vinted.fr/vetements?search_text=aspirateur%20dyson",
    "https://www.vinted.fr/vetements?search_text=lampe%20design",
    "https://www.vinted.fr/vetements?search_text=enceinte%20bluetooth",
    "https://www.vinted.fr/vetements?search_text=airfryer"
]

for url in search_urls:
    repo.add_search_configuration(user_id, url)

print(f"{len(search_urls)} URLs ajoutées dans SearchConfigurations !")
