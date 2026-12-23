#!/usr/bin/env python3
"""Construit les pages du site à partir d'une seule mise en page et des textes de chaque langue :
   index.html (français) et en/index.html (anglais).
   python3 build.py
Pour une nouvelle version du jeu : changer VERSION, TAILLE_MO et les deux empreintes ci-dessous, relancer.
version.json (lu par le jeu et par le launcher) est écrit par ce script. Les notes de version viennent de
nouveautes.json, exporté depuis le jeu (Arena : python3 tools/notes_json.py ../cavale/nouveautes.json) ;
celles d'une version pas encore publiée ne sont pas montrées."""
import html
import json
import os

VERSION = "0.9.17"
TAILLE_MO = 201
MOTEUR = "4.7.1"
SHA256_GODOT = "01618858bdad3d705603923216bcc84d9d724c44535617eca538487a21b61db1"  # Cavale-windows-godot.zip (mise à jour du jeu)
SHA256_ZIP = "467ea0b0679b73cdf507cc4765dcd820955f182e3d1f995c186588e1da9851f1"    # Cavale-windows.zip (launcher)
SITE = "https://cavale-nine.vercel.app"
ZIP = "https://github.com/thoomaslef/cavale/releases/latest/download/Cavale-windows.zip"
ZIP_GODOT = "https://github.com/thoomaslef/cavale/releases/latest/download/Cavale-windows-godot.zip"
DISCORD = "https://discord.gg/aj9rHRDNE"
ITCH = "https://thoomaslef.itch.io/cavale"
DISCORD_ICON = '<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M20.3 4.4A19.6 19.6 0 0 0 15.4 3l-.6 1.3a18 18 0 0 0-5.6 0L8.6 3a19.6 19.6 0 0 0-4.9 1.5C.6 9.2-.3 13.8.1 18.3a19.8 19.8 0 0 0 6 3l1.3-2a12.8 12.8 0 0 1-2-1l.5-.4a14 14 0 0 0 12.2 0l.5.4c-.6.4-1.3.7-2 1l1.3 2a19.7 19.7 0 0 0 6-3c.5-5.2-.8-9.7-3.6-13.9ZM8.3 15.6c-1.2 0-2.2-1.1-2.2-2.4s1-2.4 2.2-2.4 2.2 1.1 2.2 2.4-1 2.4-2.2 2.4Zm7.4 0c-1.2 0-2.2-1.1-2.2-2.4s1-2.4 2.2-2.4 2.2 1.1 2.2 2.4-1 2.4-2.2 2.4Z"/></svg>'
GODOT = "https://github.com/godotengine/godot/releases/download/4.7.1-stable/Godot_v4.7.1-stable_win64.exe.zip"
STUDIO = "https://www.tommy-studio.pro"

DL_ICON = ('<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
           'stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12M6 11l6 6 6-6M4 21h16"/></svg>')

# Icônes des atouts (traits, 24 × 24)
ICONS = {
    "online": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "trophy": '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4Z"/><path d="M17 6h3v2a3 3 0 0 1-3 3M7 6H4v2a3 3 0 0 0 3 3"/>',
    "film": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M10 9l5 3-5 3V9Z"/>',
    "editor": '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9L12 3Z"/><path d="M12 12l8-4.5M12 12v9M12 12L4 7.5"/>',
    "move": '<path d="M13 2L4 14h7l-1 8 9-12h-7l1-8Z"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
}


def icon(name):
    return (f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


# Maps : [fichier, nom FR, nom EN, format, ambiance FR, ambiance EN]
MAPS = [
    ["cratere", "Cratère", "Crater", "1v1", "orage", "storm"],
    ["fosse", "Fosse", "The Pit", "1v1", "nuit étoilée", "starry night"],
    ["passerelles", "Passerelles", "Walkways", "1v1", "plein soleil", "full sun"],
    ["piliers", "Pillar", "Pillar", "1v1", "coucher de soleil", "sunset"],
    ["forest", "Forest", "Forest", "1v1", "crépuscule", "dusk"],
    ["terrasses", "Terrasses", "Terraces", "1v1", "matin brumeux", "misty morning"],
    ["medina", "La Médina", "The Medina", "2v2", "matin", "morning"],
    ["crash", "Crash", "Crash", "2v2", "coucher de soleil", "sunset"],
    ["bastion", "Bastion", "Bastion", "3v3", "ciel de braise", "ember sky"],
    ["samtenkul", "Castel", "Castel", "3v3", "nuit aux braseros", "night, lit by braziers"],
    ["vieux_port", "Le Vieux Port", "The Old Port", "5v5", "couchant", "sunset"],
    ["triage", "La Gare de Triage", "The Rail Yard", "5v5", "couchant", "sunset"],
]
RANGS = [["bronze", "Bronze", "Bronze", 0], ["argent", "Argent", "Silver", 3], ["or", "Or", "Gold", 10],
         ["platine", "Platine", "Platinum", 25], ["diamant", "Diamant", "Diamond", 50],
         ["emeraude", "Émeraude", "Emerald", 100], ["secrets", "Secrets", "Secrets", 500]]

T = {
"fr": {
    "path": "/", "file": "index.html", "locale": "fr_FR", "other": "en", "other_label": "English", "other_short": "EN",
    "title": "Cavale — FPS d'arène gratuit sur PC (1v1 à 5v5, en ligne)",
    "desc": "Cavale, FPS d'arène nerveux et gratuit sur Windows : l'Unité contre la Résistance, du 1 contre 1 au 5 contre 5, "
            "parties en ligne jusqu'à 10 joueurs, rangs, tournois et éditeur de maps. Sans pay-to-win.",
    "og_desc": "L'Unité contre la Résistance. Du 1v1 au 5v5, parties en ligne jusqu'à 10 joueurs, rangs, tournois, éditeur de maps. Gratuit sur PC.",
    "og_alt": "Cavale : un rebelle au lance-roquettes face à un agent de l'Unité au Railgun",
    "genre": "Jeu de tir d'arène",
    "skip": "Aller au téléchargement",
    "nav": [["#jeu", "Le jeu"], ["#camps", "Les camps"], ["#armes", "Armes"], ["#boutique", "Boutique"], ["#maps", "Les maps"], ["#images", "Images"],
            ["#faq", "FAQ"], ["#telecharger", "Télécharger"]],
    "nav_label": "Sections de la page", "dl_short": "Télécharger",
    "hero_alt": "Un rebelle au lance-roquettes face à un agent de l'Unité armé d'un Railgun, dans une rue de banlieue la nuit",
    "unit": "L'Unité", "vs": "contre", "res": "la Résistance",
    "dl_btn": "Télécharger pour Windows",
    "meta": "Gratuit · version {v} · {mo} Mo · Windows 10 / 11 · français et anglais",
    "camps_h": "Deux camps, à armes égales",
    "unit_alt": "Un agent de l'Unité", "unit_p": "Armure bleu marine, insigne doré, gaz lacrymo et grenades de désencerclement. L'ordre, à tout prix.",
    "res_alt": "Un membre de la Résistance", "res_h": "La Résistance",
    "res_p": "Crêtes, bandanas et armes taguées, fumigènes, cocktails Molotov et mortiers d'artifice. La rue leur appartient.",
    "armes_h": "Le sol choisit ton arme",
    "armes_lead": "Pas d'inventaire, pas de menu d'achat : ton arme change avec ce que tu as sous les pieds. "
                  "Te placer, c'est déjà choisir comment tu te bats.",
    "armes": [
        ["roquette", "normal", "Sol normal", "Lance-roquettes", "Vise les pieds : l'explosion fait le reste, même quand tu rates de peu.",
         ["4 roquettes", "1 toutes les 0,8 s"]],
        ["railgun", "bleu", "Dalles bleues", "Railgun", "Un tir instantané à la lunette, du point haut. Un seul : ne le rate pas.",
         ["1 tir", "2,5 s de recharge"]],
        ["nova", "violet", "Dalles violettes", "Nova", "Des orbes de plasma qui rebondissent, puis explosent en grand.",
         ["2 orbes", "gros rayon"]],
    ],
    "armes_plus": [["katana", "Katana", "Bondis, tranche, et renvoie les tirs au bon moment."], ["tempete", "Tempête", "Fusil d'assaut, 30 balles."],
                   ["arc", "Canon Arc", "Un arc électrique qui s'accroche à la cible."]],
    "armes_plus_p": "<strong>Et aussi à ramasser</strong>, en Binômes et dans les maps de la communauté : mitraillette Furet, "
                    "sniper Faucon, pistolet Vipère, fusil à pompe Bélier, et les grenades propres à chaque camp.",
    "news_h": "Quoi de neuf dans la {v}", "news_more": "Voir toute la liste",
    "jeu_h": "Un FPS d'arène nerveux, sans pay-to-win",
    "jeu_lead": "Sauter, planer, sprinter, rebondir sur les murs : tout se joue à l'adresse. Chaque arme dépend du sol sous tes pieds, "
                "et la boutique ne vend que de l'apparence. Les deux camps sont strictement à égalité.",
    "modes_h": "Quatre modes, du duel au 5 contre 5",
    "modes": [
        ["1 contre 1", "maps/cratere", "Règlement de comptes", "Duel à 3 vies pendant que le gaz lacrymo referme l'arène."],
        ["2 contre 2", "maps/medina", "Binômes", "Contrôle de la map : armes et objets à ramasser."],
        ["3 contre 3", "maps/bastion", "Évasion", "Un évadé surarmé contre trois gardiens : atteindre le poteau ou tomber."],
        ["5 contre 5", "maps/triage", "Le Convoi", "Escorte le train de lingots jusqu'à l'arrivée… ou arrête-le."],
    ],
    "academie": "Et l'<strong>Académie</strong> : chacun pour soi contre des bots, pour s'entraîner aux sauts et à la visée.",
    "feats": [
        ["online", "Parties en ligne", "", "Rejoins une partie en cours ou héberge la tienne : jusqu'à 10 joueurs et 8 spectateurs, tchat écrit et vocal."],
        ["trophy", "Tournois", "", "Crée ton tournoi en 1 contre 1, de 4 à 16 joueurs, avec des billets à gagner."],
        ["film", "Studio", "", "Tes 10 dernières parties enregistrées, à revoir sous tous les angles et à partager."],
        ["editor", "Éditeur de maps", "", "Construis, sculpte et éclaire tes arènes, puis publie-les pour toute la communauté."],
        ["move", "Grappin, rails et portails", "", "Jetpack, baskets à ressorts, saltos sur les tremplins : chaque map a ses raccourcis."],
        ["target", "Défis et succès", "", "Défis du jour et de la semaine, série de connexion, coffres-forts à faire sauter."],
    ],
    "rangs_h": "Grimpe de Bronze à Émeraude",
    "rangs_p": "Un rang par format (1v1, 2v2, 3v3, 5v5), tenu par le serveur : +1 par victoire, −1 par défaite ou abandon. Ta place s'affiche à côté de ton pseudo.",
    "shop_h": "Une boutique 100 % cosmétique",
    "shop_lead": "Tenues et skins d'armes, de Commun à Légendaire, achetés avec les billets gagnés en jouant. Aucun avantage en partie.",
    "shop": [["boutique/sentinelle", "Sentinelle", "Tenue légendaire de l'Unité"],
             ["boutique/etincelle", "Étincelle", "Tenue légendaire de la Résistance"]],
    "shop_skins": "Skins d'armes animés : Galaxie, Aurore boréale, Braise, Océan…",
    "shop_skins_alt": "Six skins d'armes : Titan, Empereur, Sceptre de feu, Braise, Galaxie et Océan",
    "maps_more_h": "+ les maps de la communauté",
    "maps_more_p": "Créées avec l'éditeur et partagées en ligne.",
    "rangs_alt": "Badges des rangs",
    "maps_h": "Douze maps, douze ambiances",
    "maps_lead": "Chaque map a son ciel et sa lumière. Et l'éditeur intégré permet de construire les tiennes.",
    "images_h": "Images", "images_lead": "Captures du jeu.",
    "shots": [["convoi", "Le Convoi à la Gare de Triage : la locomotive et son wagon de lingots", "Le Convoi · Gare de Triage"],
              ["legendaire", "Un joueur de la Résistance en tenue Étincelle, lance-roquettes Titan en main", "Tenue Étincelle"],
              ["cratere", "Règlement de comptes au Cratère sous l'orage", "Règlement de comptes · Cratère"],
              ["go", "Le « GO ! » du début de manche, en Binômes", "Début de manche · Binômes"],
              ["piliers", "Règlement de comptes à Pillar au coucher du soleil", "Règlement de comptes · Pillar"],
              ["accueil", "L'écran d'accueil du jeu", "L'accueil du jeu"]],
    "req_h": "Configuration requise",
    "req_lead": "Cavale tourne sur la plupart des PC, y compris les portables sans carte graphique dédiée (en qualité basse, choisie automatiquement).",
    "req": [["Système", "Windows 10 ou 11, 64 bits"], ["Processeur", "Double cœur 2 GHz (quadricœur conseillé)"], ["Mémoire", "4 Go (8 Go conseillés)"],
            ["Carte graphique", "Compatible OpenGL 3.3 : puce intégrée Intel ou AMD récente en qualité basse ; GTX 1050 / RX 560 ou mieux en qualité haute"],
            ["Espace disque", "{mo} Mo"], ["Réseau", "Internet pour jouer en ligne (le jeu marche aussi hors ligne contre des bots)"],
            ["Langues", "Français, anglais"]],
    "inst_h": "Installer et jouer", "inst_lead": "Pas d'installation : on dézippe et on lance.",
    "steps": [["Télécharge le zip et dézippe-le", "(clic droit → Extraire tout)."],
              ["Lance Cavale.exe.", "Si Windows affiche « Windows a protégé votre ordinateur », clique sur « Informations complémentaires » puis « Exécuter quand même » : c'est normal pour un petit jeu indépendant non signé."],
              ["Choisis ton pseudo", "et lance une partie contre des bots, ou rejoins une partie en ligne depuis « Jouer »."],
              ["Pour héberger :", "la première fois, Windows demande l'accès au réseau : coche « Réseaux privés » et « Réseaux publics ». Le jeu ouvre le port de ta box tout seul (UPnP) ; sinon, ouvre le port 24680 en UDP vers ton PC."]],
    "dl_h": "Prêt à cavaler ?",
    "dl_lead": "Gratuit, sans compte, sans publicité. Le jeu se met à jour tout seul.",
    "dl_btn2": "Télécharger Cavale", "github": "Le jeu sur GitHub", "discord": "Rejoindre le Discord", "itch": "Aussi sur itch.io",
    "discord_title": "Le Discord de Cavale : trouve des joueurs, partage tes maps et signale un bug",
    "blocked_sum": "Windows bloque <code>Cavale.exe</code> (« Contrôle intelligent des applications ») ?",
    "blocked_p": "Windows 11 bloque les programmes qui ne sont pas signés par un éditeur reconnu, sans bouton pour passer outre. Solution gratuite, sans rien désactiver : lancer le jeu avec le moteur Godot officiel, qui est signé.",
    "blocked": ["Télécharge <a href=\"{zg}\">Cavale pour Godot</a> et dézippe-le : tu obtiens un dossier <code>Cavale</code> avec <code>Cavale.pck</code>.",
                "Télécharge le moteur <a href=\"{g}\">Godot 4.7.1</a> (exactement cette version) et ouvre le zip.",
                "Copie <code>Godot_v4.7.1-stable_win64.exe</code> dans le dossier <code>Cavale</code>, à côté de <code>Cavale.pck</code>.",
                "Renomme-le en <code>Cavale.exe</code> (même nom que le <code>.pck</code>, sinon c'est l'éditeur Godot qui s'ouvre).",
                "Double-clique sur <code>Cavale.exe</code> : le jeu se lance. Tu peux jouer en ligne avec ceux qui ont la version normale."],
    "faq_h": "Questions fréquentes",
    "faq": [
        ["Cavale est-il vraiment gratuit ?", "Oui : gratuit, sans compte et sans publicité. La boutique ne vend que de l'apparence (tenues, skins d'armes) contre des billets gagnés en jouant ; on peut aussi acheter des billets, mais ça ne donne aucun avantage en partie."],
        ["Sur quels systèmes tourne Cavale ?", "Sur Windows 10 et 11 (64 bits). Il n'y a pas encore de version Mac ou Linux."],
        ["Peut-on jouer à plusieurs ?", "Oui : en ligne jusqu'à 10 joueurs (et 8 spectateurs) dans des parties publiques ou privées, sur le même wifi, ou seul contre des bots. Des tournois en 1 contre 1 se créent directement dans le jeu."],
        ["Windows dit que l'éditeur est inconnu, c'est normal ?", "Oui, c'est le cas de beaucoup de petits jeux indépendants qui ne sont pas signés. Clique sur « Informations complémentaires » puis « Exécuter quand même ». Si Windows 11 ne propose pas ce bouton, suis la solution de la section <a href=\"#telecharger\">Télécharger</a>."],
        ["Le jeu marche-t-il à la manette ?", "Oui, toutes les actions se jouent à la manette, et toutes les touches se changent dans les options."],
        ["Le jeu est-il en anglais ?", "Oui : Cavale est en français et en anglais. Il choisit la langue de ton ordinateur ; tu peux la changer dans Options → Interface."],
        ["Comment signaler un bug ?", "Avec le bouton « Signaler un bug » en bas de l'écran d'accueil : ton message part directement, avec les informations techniques utiles."],
    ],
    "priv_h": "Confidentialité",
    "priv_lead": "Pas de compte, pas d'e-mail, pas de publicité. Voici tout ce qui sort de ton PC, et pourquoi.",
    "priv": [
        ["Sur ton PC", "Réglages, pseudo, statistiques, défis, replays et maps perso restent enregistrés sur ton ordinateur."],
        ["Parties en ligne", "Une partie publique apparaît dans la liste des parties (base Supabase, serveurs à Paris) avec son nom, son mode, sa map, le nombre de joueurs et l'adresse IP de l'hôte, pour que les autres puissent la rejoindre. Elle disparaît de la liste 2 minutes après la fin. Les joueurs se connectent à l'hôte, qui voit donc leur adresse IP. Pour passer les box sans ouvrir de port, le jeu demande ton adresse vue d'Internet à un serveur public (STUN, de Google ou Cloudflare), et quand tu rejoins une partie de la liste, ton adresse IP et ton port publics sont déposés une minute au plus pour que l'hôte puisse t'ouvrir sa box. Le tchat écrit et le vocal passent par l'hôte : rien n'est enregistré."],
        ["Billets, classement, tournois et maps", "Un identifiant tiré au hasard par ton PC (pas de compte) sert à garder en ligne ton solde de billets et ses mouvements, ton pseudo, ton pays, ta réputation dans chaque format (calculée par le serveur à partir de tes parties classées : format, début, fin et résultat), ton nombre de victoires, tes tournois et les maps que tu publies (avec leurs notes et signalements). Tu peux retirer tes maps toi-même dans le jeu."],
        ["Achats de billets", "Le paiement se fait sur une page sécurisée de Stripe : Cavale ne voit jamais ta carte. On garde seulement la référence du paiement et le nombre de billets crédités, pour éviter les doubles crédits."],
        ["Rapports de plantage", "Si le jeu plante, un rapport part à Sentry (serveurs en Europe) : version, mode et map, système, carte graphique et fin du journal du jeu, sans ton nom d'utilisateur Windows. Ni pseudo, ni e-mail ; l'adresse IP n'est pas conservée (au plus le pays et la ville qu'on en déduit). Désactivable : Options → Interface → « Envoyer les rapports de plantage »."],
    ],
    "abuse_h": "Anti-abus",
    "abuse": ["Pour bloquer le spam de la liste des parties, des maps et du classement, l'adresse IP est utilisée sous forme d'empreinte anonymisée (avec une clé secrète), effacée au bout de 2 jours.",
              "La mise à jour automatique lit le numéro de la dernière version sur ce site et télécharge les fichiers sur GitHub.",
              "« Signaler un bug » envoie ton message, le contact que tu choisis d'ajouter (facultatif), ton pseudo, la version du jeu et la fin du journal du jeu, pour corriger le problème."],
    "site_h": "Ce site",
    "site": ["Aucun cookie, aucune mesure d'audience, aucune publicité. Tout, polices comprises, vient de ce serveur.",
             "Pour faire retirer ton pseudo du classement ou une map, ou pour toute question sur tes données : contacte <a href=\"{studio}\">Tommy Studio</a>."],
    "legal_h": "Mentions légales",
    "legal": ["Éditeur : <a href=\"{studio}\">Tommy Studio</a>.",
              "Hébergement du site : Vercel Inc., 440 N Barranca Ave #4133, Covina, CA 91723, États-Unis.",
              "Téléchargements : GitHub. Services du jeu : Supabase (base de données, Paris), Sentry (rapports de plantage, Union européenne), Stripe (paiements)."],
    "foot": "Cavale · un jeu <a href=\"{studio}\">Tommy Studio</a> · <a href=\"/confidentialite/\">Confidentialité et mentions légales</a>",
    "priv_title": "Confidentialité et mentions légales · Cavale", "priv_back": "← Retour à Cavale", "priv_path": "/confidentialite/",
    "priv_file": "confidentialite/index.html",
    "credits": "Personnages et décors : Quaternius (CC0) · Bâtiments et décors : Kenney et KayKit (CC0) · Armes, tenues et objets : Meshy AI et Tripo · Illustrations : Higgsfield · Drapeaux : flag-icons (MIT) · Polices : Inter et Barlow (OFL) · Moteur : Godot",
    "ids": {"jeu": "jeu", "camps": "camps", "armes": "armes", "news": "nouveautes", "shop": "boutique", "maps": "maps", "images": "images", "config": "configuration", "installer": "installer",
            "faq": "faq", "telecharger": "telecharger", "priv": "confidentialite"},
},
"en": {
    "path": "/en/", "file": "en/index.html", "locale": "en_US", "other": "fr", "other_label": "Français", "other_short": "FR",
    "title": "Cavale — Free arena FPS for PC (1v1 to 5v5, online)",
    "desc": "Cavale is a fast, free arena FPS for Windows: the Unit against the Resistance, from 1v1 to 5v5, "
            "online games with up to 10 players, ranks, tournaments and a map editor. No pay-to-win.",
    "og_desc": "The Unit against the Resistance. 1v1 to 5v5, online games with up to 10 players, ranks, tournaments, map editor. Free on PC.",
    "og_alt": "Cavale: a rebel with a rocket launcher facing a Unit officer with a Railgun",
    "genre": "Arena shooter",
    "skip": "Skip to download",
    "nav": [["#game", "The game"], ["#factions", "Factions"], ["#weapons", "Weapons"], ["#shop", "Shop"], ["#maps", "Maps"], ["#screenshots", "Screenshots"],
            ["#faq", "FAQ"], ["#download", "Download"]],
    "nav_label": "Page sections", "dl_short": "Download",
    "hero_alt": "A rebel with a rocket launcher facing a Unit officer armed with a Railgun, in a suburban street at night",
    "unit": "The Unit", "vs": "vs", "res": "the Resistance",
    "dl_btn": "Download for Windows",
    "meta": "Free · version {v} · {mo} MB · Windows 10 / 11 · English and French",
    "camps_h": "Two factions, evenly matched",
    "unit_alt": "A Unit officer", "unit_p": "Navy blue armor, gold badge, tear gas and stun grenades. Order, at any cost.",
    "res_alt": "A member of the Resistance", "res_h": "The Resistance",
    "res_p": "Mohawks, bandanas and tagged weapons, smoke grenades, Molotov cocktails and firework mortars. The streets belong to them.",
    "armes_h": "The ground picks your weapon",
    "armes_lead": "No inventory, no buy menu: your weapon changes with what's under your feet. "
                  "Where you stand is how you fight.",
    "armes": [
        ["roquette", "normal", "Normal ground", "Rocket launcher", "Aim at their feet: the blast does the rest, even on a near miss.",
         ["4 rockets", "1 every 0.8 s"]],
        ["railgun", "bleu", "Blue tiles", "Railgun", "One instant scoped shot from the high ground. Just one: make it count.",
         ["1 shot", "2.5 s reload"]],
        ["nova", "violet", "Purple tiles", "Nova", "Plasma orbs that bounce, then blow up big.",
         ["2 orbs", "wide blast"]],
    ],
    "armes_plus": [["katana", "Katana", "Lunge in, slice, and deflect shots with good timing."], ["tempete", "Storm", "Assault rifle, 30 rounds."],
                   ["arc", "Arc Cannon", "An electric arc that latches onto its target."]],
    "armes_plus_p": "<strong>Also up for grabs</strong>, in Duos and on community maps: Ferret SMG, "
                    "Hawk sniper rifle, Viper pistol, Ram pump shotgun, and each faction's own grenades.",
    "news_h": "What's new in {v}", "news_more": "See the full list",
    "jeu_h": "A fast arena FPS, no pay-to-win",
    "jeu_lead": "Jump, glide, sprint, bounce off walls: it's all about skill. Your weapon depends on the ground under your feet, "
                "and the shop only sells looks. Both factions are perfectly balanced.",
    "modes_h": "Four modes, from duels to 5v5",
    "modes": [
        ["1v1", "maps/cratere", "Showdown", "A 3-life duel while tear gas closes in on the arena."],
        ["2v2", "maps/medina", "Duos", "Map control: weapons and items to pick up."],
        ["3v3", "maps/bastion", "Escape", "One heavily armed escapee against three guards: reach the post or fall."],
        ["5v5", "maps/triage", "The Convoy", "Escort the gold train to the finish… or stop it."],
    ],
    "academie": "And the <strong>Academy</strong>: free-for-all against bots, to practice jumping and aiming.",
    "feats": [
        ["online", "Online games", "", "Join a game in progress or host your own: up to 10 players and 8 spectators, text and voice chat."],
        ["trophy", "Tournaments", "", "Create your own 1v1 tournament, 4 to 16 players, with tickets to win."],
        ["film", "Studio", "", "Your last 10 games recorded, to rewatch from every angle and share."],
        ["editor", "Map editor", "", "Build, sculpt and light your arenas, then publish them for the whole community."],
        ["move", "Grappling hook, rails and portals", "", "Jetpack, spring sneakers, flips off launch pads: every map has its shortcuts."],
        ["target", "Challenges and achievements", "", "Daily and weekly challenges, login streaks, safes to blow up."],
    ],
    "rangs_h": "Climb from Bronze to Emerald",
    "rangs_p": "One rank per format (1v1, 2v2, 3v3, 5v5), run by the server: +1 per win, −1 per loss or quit. Your position shows next to your nickname.",
    "shop_h": "A 100% cosmetic shop",
    "shop_lead": "Outfits and weapon skins, from Common to Legendary, bought with tickets earned by playing. No in-game advantage.",
    "shop": [["boutique/sentinelle", "Sentinel", "Legendary Unit outfit"],
             ["boutique/etincelle", "Spark", "Legendary Resistance outfit"]],
    "shop_skins": "Animated weapon skins: Galaxy, Northern Lights, Ember, Ocean…",
    "shop_skins_alt": "Six weapon skins: Titan, Emperor, Fire scepter, Ember, Galaxy and Ocean",
    "maps_more_h": "+ community maps",
    "maps_more_p": "Built with the editor and shared online.",
    "rangs_alt": "Rank badges",
    "maps_h": "Twelve maps, twelve moods",
    "maps_lead": "Every map has its own sky and light. And the built-in editor lets you build your own.",
    "images_h": "Screenshots", "images_lead": "In-game captures.",
    "shots": [["convoi", "The Convoy at the Rail Yard: the locomotive and its wagon of gold bars", "The Convoy · Rail Yard"],
              ["legendaire", "A Resistance player in the Spark outfit, holding the Titan rocket launcher", "Spark outfit"],
              ["cratere", "Showdown at Crater during a storm", "Showdown · Crater"],
              ["go", "The \"GO!\" at the start of a round, in Duos", "Round start · Duos"],
              ["piliers", "Showdown at Pillar at sunset", "Showdown · Pillar"],
              ["accueil", "The game's home screen", "The home screen"]],
    "req_h": "System requirements",
    "req_lead": "Cavale runs on most PCs, including laptops without a dedicated graphics card (on low quality, picked automatically).",
    "req": [["OS", "Windows 10 or 11, 64-bit"], ["Processor", "Dual core 2 GHz (quad core recommended)"], ["Memory", "4 GB (8 GB recommended)"],
            ["Graphics", "OpenGL 3.3 compatible: recent Intel or AMD integrated graphics on low quality; GTX 1050 / RX 560 or better on high quality"],
            ["Storage", "{mo} MB"], ["Network", "Internet to play online (the game also works offline against bots)"],
            ["Languages", "English, French"]],
    "inst_h": "Install and play", "inst_lead": "No installer: unzip and play.",
    "steps": [["Download the zip and unzip it", "(right click → Extract All)."],
              ["Run Cavale.exe.", "If Windows shows \"Windows protected your PC\", click \"More info\" then \"Run anyway\": that's normal for a small unsigned indie game."],
              ["Choose your nickname", "and start a game against bots, or join an online game from \"Play\"."],
              ["To host:", "the first time, Windows asks for network access: check \"Private networks\" and \"Public networks\". The game opens your router's port by itself (UPnP); otherwise, forward UDP port 24680 to your PC."]],
    "dl_h": "Ready to run?",
    "dl_lead": "Free, no account, no ads. The game updates itself.",
    "dl_btn2": "Download Cavale", "github": "The game on GitHub", "discord": "Join the Discord", "itch": "Also on itch.io",
    "discord_title": "The Cavale Discord: find players, share your maps and report bugs",
    "blocked_sum": "Windows blocks <code>Cavale.exe</code> (\"Smart App Control\")?",
    "blocked_p": "Windows 11 can block programs that aren't signed by a known publisher, with no button to bypass it. Free fix, without turning anything off: run the game with the official Godot engine, which is signed.",
    "blocked": ["Download <a href=\"{zg}\">Cavale for Godot</a> and unzip it: you get a <code>Cavale</code> folder with <code>Cavale.pck</code>.",
                "Download the <a href=\"{g}\">Godot 4.7.1</a> engine (exactly this version) and open the zip.",
                "Copy <code>Godot_v4.7.1-stable_win64.exe</code> into the <code>Cavale</code> folder, next to <code>Cavale.pck</code>.",
                "Rename it to <code>Cavale.exe</code> (same name as the <code>.pck</code>, otherwise the Godot editor opens).",
                "Double-click <code>Cavale.exe</code>: the game starts. You can play online with people who have the regular version."],
    "faq_h": "Frequently asked questions",
    "faq": [
        ["Is Cavale really free?", "Yes: free, no account and no ads. The shop only sells looks (outfits, weapon skins) for tickets earned by playing; you can also buy tickets, but they give no in-game advantage."],
        ["What systems does Cavale run on?", "Windows 10 and 11 (64-bit). There's no Mac or Linux version yet."],
        ["Can I play with friends?", "Yes: online with up to 10 players (and 8 spectators) in public or private games, on the same wifi, or alone against bots. 1v1 tournaments can be created right in the game."],
        ["Windows says the publisher is unknown, is that normal?", "Yes, that's the case for many small unsigned indie games. Click \"More info\" then \"Run anyway\". If Windows 11 doesn't show that button, follow the fix in the <a href=\"#download\">Download</a> section."],
        ["Does the game support controllers?", "Yes, every action can be played with a controller, and every key can be rebound in the options."],
        ["Is the game in English?", "Yes: Cavale is in English and French. It picks your computer's language; you can change it in Options → Interface."],
        ["How do I report a bug?", "With the \"Report a bug\" button at the bottom of the home screen: your message is sent directly, with the useful technical details."],
    ],
    "priv_h": "Privacy",
    "priv_lead": "No account, no email, no ads. Here is everything that leaves your PC, and why.",
    "priv": [
        ["On your PC", "Settings, nickname, stats, challenges, replays and custom maps stay saved on your computer."],
        ["Online games", "A public game shows up in the game list (Supabase database, servers in Paris) with its name, mode, map, player count and the host's IP address, so others can join. It leaves the list 2 minutes after it ends. Players connect to the host, who therefore sees their IP address. To get through routers without opening a port, the game asks a public server (STUN, from Google or Cloudflare) for your Internet-facing address, and when you join a game from the list, your public IP address and port are stored for at most one minute so the host can open their router to you. Text and voice chat go through the host: nothing is recorded."],
        ["Tickets, leaderboard, tournaments and maps", "An identifier randomly generated by your PC (no account) is used to keep your ticket balance and its history online, along with your nickname, country, reputation in each format (calculated by the server from your ranked games: format, start, end and result), number of wins, your tournaments and the maps you publish (with their ratings and reports). You can remove your maps yourself in the game."],
        ["Ticket purchases", "Payment happens on a secure Stripe page: Cavale never sees your card. We only keep the payment reference and the number of tickets credited, to avoid double credits."],
        ["Crash reports", "If the game crashes, a report goes to Sentry (servers in Europe): version, mode and map, system, graphics card and the end of the game log, without your Windows user name. No nickname, no email; the IP address isn't kept (at most the country and city derived from it). Can be turned off: Options → Interface → \"Send crash reports\"."],
    ],
    "abuse_h": "Anti-abuse",
    "abuse": ["To block spam in the game list, maps and leaderboard, the IP address is used as an anonymized fingerprint (with a secret key), deleted after 2 days.",
              "The automatic update reads the latest version number from this website and downloads the files from GitHub.",
              "\"Report a bug\" sends your message, the contact you choose to add (optional), your nickname, the game version and the end of the game log, to fix the problem."],
    "site_h": "This website",
    "site": ["No cookies, no analytics, no ads. Everything, fonts included, comes from this server.",
             "To have your nickname removed from the leaderboard or a map taken down, or for any question about your data: contact <a href=\"{studio}\">Tommy Studio</a>."],
    "legal_h": "Legal notice",
    "legal": ["Publisher: <a href=\"{studio}\">Tommy Studio</a>.",
              "Website hosting: Vercel Inc., 440 N Barranca Ave #4133, Covina, CA 91723, USA.",
              "Downloads: GitHub. Game services: Supabase (database, Paris), Sentry (crash reports, European Union), Stripe (payments)."],
    "foot": "Cavale · a <a href=\"{studio}\">Tommy Studio</a> game · <a href=\"/en/privacy/\">Privacy and legal notice</a>",
    "priv_title": "Privacy and legal notice · Cavale", "priv_back": "← Back to Cavale", "priv_path": "/en/privacy/",
    "priv_file": "en/privacy/index.html",
    "credits": "Characters and props: Quaternius (CC0) · Buildings and props: Kenney and KayKit (CC0) · Weapons, outfits and objects: Meshy AI and Tripo · Illustrations: Higgsfield · Flags: flag-icons (MIT) · Fonts: Inter and Barlow (OFL) · Engine: Godot",
    "ids": {"jeu": "game", "camps": "factions", "armes": "weapons", "news": "whats-new", "shop": "shop", "maps": "maps", "images": "screenshots", "config": "requirements", "installer": "install",
            "faq": "faq", "telecharger": "download", "priv": "privacy"},
},
}


def e(s):
    return html.escape(s, quote=True)


def _num(v):
    return tuple(int(x) for x in v.split("."))


def notes():
    """Notes des versions déjà publiées, la plus récente d'abord."""
    root = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(root, "nouveautes.json"), encoding="utf-8") as f:
        return [n for n in json.load(f) if _num(n["version"]) <= _num(VERSION)]


def fmt(s):
    return s.format(v=VERSION, mo=TAILLE_MO, zg=ZIP_GODOT, g=GODOT, studio=STUDIO)


def picture(src, alt, w, h, lazy=True, extra=""):
    base = src.rsplit(".", 1)[0]
    lz = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return (f'<picture><source srcset="/img/{base}.webp" type="image/webp">'
            f'<img src="/img/{src}" alt="{e(alt)}" width="{w}" height="{h}"{lz}{extra}></picture>')


def page(lang):
    t = T[lang]
    o = T[t["other"]]
    i = t["ids"]
    url = SITE + t["path"]
    nav = "\n      ".join(f'<a href="{h}">{e(l)}</a>' for h, l in t["nav"])
    ld = {
        "@context": "https://schema.org", "@type": "VideoGame", "name": "Cavale", "url": url,
        "image": SITE + "/img/partage.jpg", "inLanguage": ["fr", "en"], "description": t["desc"],
        "genre": ["FPS", t["genre"]], "gamePlatform": "PC", "operatingSystem": "Windows 10, Windows 11",
        "applicationCategory": "Game", "playMode": ["SinglePlayer", "MultiPlayer"], "numberOfPlayers": {"@type": "QuantitativeValue", "minValue": 1, "maxValue": 10},
        "softwareVersion": VERSION, "downloadUrl": ZIP, "fileSize": f"{TAILLE_MO} MB",
        "screenshot": [SITE + f"/img/{s[0]}.jpg" for s in t["shots"]],
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR", "availability": "https://schema.org/InStock"},
        "author": {"@type": "Organization", "name": "Tommy Studio", "url": STUDIO},
        "publisher": {"@type": "Organization", "name": "Tommy Studio", "url": STUDIO},
        "sameAs": [DISCORD, ITCH, "https://github.com/thoomaslef/cavale"],
    }
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a.replace('href="#', f'href="{url}#')}}
        for q, a in t["faq"]]}
    modes = "\n      ".join(
        f'<div class="mode">{picture(img + ".jpg", h, 1280, 720)}<div><span class="tag">{e(tag)}</span><h3>{e(h)}</h3><p>{e(p)}</p></div></div>'
        for tag, img, h, p in t["modes"])
    feats = "\n      ".join(
        f'<div class="feat"><span class="ico">{icon(ic)}</span><h3>{e(h)}</h3><p>{e(p)}</p></div>'
        for ic, h, _new, p in t["feats"])
    rangs = "".join(
        f'<figure><img width="64" height="64" src="/img/rangs/{f}.png" alt="" loading="lazy">'
        f'<figcaption>{e(fr if lang == "fr" else en)}</figcaption></figure>'
        for f, fr, en, n in RANGS)
    armes = "\n      ".join(
        f'<article class="arme {sol}"><div class="scene"><span class="dalle"></span>'
        f'<img src="/img/armes/{img}.webp" alt="" width="900" height="480" loading="lazy" decoding="async"></div>'
        f'<div class="txt"><span class="tag">{e(tag)}</span><h3>{e(h)}</h3><p>{e(p)}</p><ul>{"".join(f"<li>{e(c)}</li>" for c in chips)}</ul></div></article>'
        for img, sol, tag, h, p, chips in t["armes"])
    armes_plus = "\n      ".join(
        f'<div class="arme-plus"><img src="/img/armes/{img}.webp" alt="" width="900" height="480" loading="lazy" decoding="async">'
        f'<div><h3>{e(h)}</h3><p>{e(p)}</p></div></div>' for img, h, p in t["armes_plus"])
    last = notes()[0]
    li = [f"<li>{e(x)}</li>" for x in last[lang]]
    news = f'<ul class="news">\n      {"".join(li[:6])}\n    </ul>'
    if len(li) > 6:
        news += f'\n    <details class="news-more"><summary>{e(t["news_more"])}</summary><ul class="news">{"".join(li[6:])}</ul></details>'
    shop = "\n      ".join(
        f'<figure class="legend">{picture(img + ".jpg", n + " · " + c, 600, 800)}<figcaption><span>{e(c)}</span><strong>{e(n)}</strong></figcaption></figure>'
        for img, n, c in t["shop"])
    maps = "\n      ".join(
        f'<figure>{picture(f"maps/{f}.jpg", (fr if lang == "fr" else en), 768, 432)}'
        f'<figcaption>{e(fr if lang == "fr" else en)} <span>{fmt_} · {e(af if lang == "fr" else ae)}</span></figcaption></figure>'
        for f, fr, en, fmt_, af, ae in MAPS)
    maps += f'\n      <div class="map-more"><strong>{e(t["maps_more_h"])}</strong><span>{e(t["maps_more_p"])}</span></div>'
    shots = "\n      ".join(f'<figure>{picture(f + ".jpg", alt, 1280, 720)}<figcaption>{e(cap)}</figcaption></figure>'
                           for f, alt, cap in t["shots"])
    req = "\n      ".join(f'<tr><th scope="row">{e(k)}</th><td>{e(fmt(v))}</td></tr>' for k, v in t["req"])
    steps = "\n      ".join(f'<li><strong>{e(a)}</strong> <span>{e(b)}</span></li>' for a, b in t["steps"])
    blocked = "\n        ".join(f"<li>{fmt(x)}</li>" for x in t["blocked"])
    faq = "\n    ".join(f'<details><summary>{e(q)}</summary><p>{a}</p></details>' for q, a in t["faq"])
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["desc"])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="fr" href="{SITE}/">
<link rel="alternate" hreflang="en" href="{SITE}/en/">
<link rel="alternate" hreflang="x-default" href="{SITE}/en/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cavale">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e(t["og_desc"])}">
<meta property="og:image" content="{SITE}/img/partage.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(t["og_alt"])}">
<meta property="og:locale" content="{t["locale"]}">
<meta property="og:locale:alternate" content="{o["locale"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(t["title"])}">
<meta name="twitter:description" content="{e(t["og_desc"])}">
<meta name="twitter:image" content="{SITE}/img/partage.jpg">
<meta name="theme-color" content="#111214">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" type="image/png" href="/img/icone.png">
<link rel="apple-touch-icon" href="/img/icone.png">
<link rel="preload" href="/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/barlow-condensed-latin-800-italic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/img/hero.webp" as="image" type="image/webp" fetchpriority="high">
<link rel="stylesheet" href="/style.css">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False)}
</script>
<script type="application/ld+json">
{json.dumps(faq_ld, ensure_ascii=False)}
</script>
</head>
<body>
<a class="skip" href="#{i["telecharger"]}">{e(t["skip"])}</a>

<header class="top">
  <div class="wrap">
    <img src="/img/icone.png" alt="" width="34" height="34">
    <a class="brand" href="{t["path"]}">CAVALE</a>
    <a class="dl-mobile" href="#{i["telecharger"]}">{e(t["dl_short"])}</a>
    <nav aria-label="{e(t["nav_label"])}">
      {nav}
    </nav>
    <a class="discord" href="{DISCORD}" rel="noopener" aria-label="Discord" title="{e(t["discord_title"])}">{DISCORD_ICON}<span>Discord</span></a>
    <a class="lang" href="{o["path"]}" hreflang="{t["other"]}" lang="{t["other"]}" title="{e(t["other_label"])}">{t["other_short"]}</a>
  </div>
</header>

<main>
<div class="hero">
  {picture("hero.jpg", t["hero_alt"], 1920, 1080, lazy=False)}
  <div class="wrap">
    <h1 class="logo"><picture><source srcset="/img/logo.webp" type="image/webp"><img src="/img/logo.png" alt="Cavale" width="900" height="253"></picture></h1>
    <p class="camps"><span class="u">{e(t["unit"])}</span> <span class="vs">{e(t["vs"])}</span> <span class="r">{e(t["res"])}</span></p>
    <div class="cta">
      <a class="btn main" href="{ZIP}">
        {DL_ICON}
        {e(t["dl_btn"])}
      </a>
      <span class="meta">{e(fmt(t["meta"]))}</span>
    </div>
  </div>
</div>

<section id="{i["camps"]}">
  <div class="wrap">
    <h2>{e(t["camps_h"])}</h2>
    <div class="camps-grid">
      <div class="camp u">{picture("unite.jpg", t["unit_alt"], 600, 800)}<div><h3>{e(t["unit"])}</h3><p>{e(t["unit_p"])}</p></div></div>
      <div class="camp r">{picture("resistance.jpg", t["res_alt"], 600, 800)}<div><h3>{e(t["res_h"])}</h3><p>{e(t["res_p"])}</p></div></div>
    </div>
  </div>
</section>

<section id="{i["armes"]}" class="armes">
  <div class="wrap">
    <h2>{e(t["armes_h"])}</h2>
    <p class="lead">{e(t["armes_lead"])}</p>
    <div class="armes-grid">
      {armes}
    </div>
    <div class="armes-plus">
      {armes_plus}
      <p>{t["armes_plus_p"]}</p>
    </div>
  </div>
</section>

<section id="{i["jeu"]}">
  <div class="wrap">
    <h2>{e(t["jeu_h"])}</h2>
    <p class="lead">{e(t["jeu_lead"])}</p>
    <h3 class="sub">{e(t["modes_h"])}</h3>
    <div class="modes">
      {modes}
    </div>
    <p class="aside">{t["academie"]}</p>
    <div class="feats">
      {feats}
    </div>
    <div class="rangs-band">
      <div><h3>{e(t["rangs_h"])}</h3><p>{e(t["rangs_p"])}</p></div>
      <div class="rangs">{rangs}</div>
    </div>
  </div>
</section>

<section id="{i["shop"]}" class="shop">
  <div class="wrap">
    <h2>{e(t["shop_h"])}</h2>
    <p class="lead">{e(t["shop_lead"])}</p>
    <div class="shop-grid">
      {shop}
      <figure class="skins">{picture("boutique/skins.jpg", t["shop_skins_alt"], 1280, 934)}<figcaption>{e(t["shop_skins"])}</figcaption></figure>
    </div>
  </div>
</section>

<section id="{i["maps"]}">
  <div class="wrap">
    <h2>{e(t["maps_h"])}</h2>
    <p class="lead">{e(t["maps_lead"])}</p>
    <div class="maps">
      {maps}
    </div>
  </div>
</section>

<section id="{i["images"]}" style="padding-top:0">
  <div class="wrap">
    <h2>{e(t["images_h"])}</h2>
    <p class="lead">{e(t["images_lead"])}</p>
    <div class="shots">
      {shots}
    </div>
  </div>
</section>

<section class="setup" style="padding-top:0">
  <div class="wrap two-col">
    <div id="{i["installer"]}">
      <h2>{e(t["inst_h"])}</h2>
      <p class="lead">{e(t["inst_lead"])}</p>
      <ol class="steps">
        {steps}
      </ol>
    </div>
    <div id="{i["config"]}">
      <h2>{e(t["req_h"])}</h2>
      <p class="lead">{e(t["req_lead"])}</p>
      <table class="req">
        {req}
      </table>
    </div>
  </div>
</section>

<section id="{i["news"]}" style="padding-top:0">
  <div class="wrap">
    <h2>{e(fmt(t["news_h"]))}</h2>
    {news}
  </div>
</section>

<section id="{i["telecharger"]}" class="download">
  <div class="wrap">
    <h2>{e(t["dl_h"])}</h2>
    <p class="lead" style="margin:0 auto 26px">{e(t["dl_lead"])}</p>
    <div class="cta">
      <a class="btn main" href="{ZIP}">
        {DL_ICON}
        {e(t["dl_btn2"])} <span class="ver">{VERSION}</span>
      </a>
      <a class="btn ghost discord-btn" href="{DISCORD}" rel="noopener">{DISCORD_ICON} {e(t["discord"])}</a>
      <a class="btn ghost" href="{ITCH}" rel="noopener">{e(t["itch"])}</a>
      <a class="btn ghost" href="https://github.com/thoomaslef/cavale">{e(t["github"])}</a>
    </div>
    <details class="bloque">
      <summary>{t["blocked_sum"]}</summary>
      <p>{e(t["blocked_p"])}</p>
      <ol>
        {blocked}
      </ol>
    </details>
  </div>
</section>

<section id="{i["faq"]}" class="faq">
  <div class="wrap">
    <h2>{e(t["faq_h"])}</h2>
    {faq}
  </div>
</section>

</main>

<footer>
  <div class="wrap">
    <span>{fmt(t["foot"])} · <a href="{DISCORD}" rel="noopener">Discord</a> · <a href="{ITCH}" rel="noopener">itch.io</a> · <a href="{o["path"]}" hreflang="{t["other"]}" lang="{t["other"]}">{e(t["other_label"])}</a></span>
    <span>{e(t["credits"])}</span>
  </div>
</footer>

</body>
</html>
'''


def page_priv(lang):
    """Page « Confidentialité et mentions légales » (à part, pour alléger la page d'accueil)."""
    t = T[lang]
    o = T[t["other"]]
    url = SITE + t["priv_path"]
    priv = "\n      ".join(f'<div class="card"><h3>{e(h)}</h3><p>{e(p)}</p></div>' for h, p in t["priv"])
    abuse = "\n      ".join(f"<li>{e(x)}</li>" for x in t["abuse"])
    site = "\n      ".join(f"<li>{fmt(x)}</li>" for x in t["site"])
    legal = "\n      ".join(f"<li>{fmt(x)}</li>" for x in t["legal"])
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["priv_title"])}</title>
<meta name="description" content="{e(t["priv_lead"])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="fr" href="{SITE}/confidentialite/">
<link rel="alternate" hreflang="en" href="{SITE}/en/privacy/">
<meta name="theme-color" content="#111214">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" type="image/png" href="/img/icone.png">
<link rel="stylesheet" href="/style.css">
</head>
<body>
<header class="top">
  <div class="wrap">
    <img src="/img/icone.png" alt="" width="34" height="34">
    <a class="brand" href="{t["path"]}">CAVALE</a>
    <a class="back" href="{t["path"]}">{e(t["priv_back"])}</a>
    <a class="lang" href="{o["priv_path"]}" hreflang="{t["other"]}" lang="{t["other"]}" title="{e(o["priv_title"])}">{t["other_short"]}</a>
  </div>
</header>
<main>
<section class="legal">
  <div class="wrap">
    <h1 class="page-h">{e(t["priv_h"])}</h1>
    <p class="lead">{e(t["priv_lead"])}</p>
    <div class="legal-grid">
      {priv}
    </div>
    <h3>{e(t["abuse_h"])}</h3>
    <ul>
      {abuse}
    </ul>
    <h3>{e(t["site_h"])}</h3>
    <ul>
      {site}
    </ul>
    <h3>{e(t["legal_h"])}</h3>
    <ul>
      {legal}
    </ul>
  </div>
</section>
</main>
<footer>
  <div class="wrap">
    <span>{fmt(t["foot"])}</span>
    <span>{e(t["credits"])}</span>
  </div>
</footer>
</body>
</html>
'''


def sitemap():
    from datetime import date
    today = date.today().isoformat()
    urls = []
    for path in ("/confidentialite/", "/en/privacy/"):
        urls.append(f"  <url>\n    <loc>{SITE}{path}</loc>\n    <lastmod>{today}</lastmod>\n  </url>")
    for lang in ("fr", "en"):
        urls.append(f'''  <url>
    <loc>{SITE}{T[lang]["path"]}</loc>
    <lastmod>{today}</lastmod>
    <xhtml:link rel="alternate" hreflang="fr" href="{SITE}/"/>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE}/en/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/en/"/>
  </url>''')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(urls) + "\n</urlset>\n")


if __name__ == "__main__":
    root = os.path.dirname(os.path.abspath(__file__))
    for lang in ("fr", "en"):
        path = os.path.join(root, T[lang]["file"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8").write(page(lang))
        print("écrit", T[lang]["file"])
        path = os.path.join(root, T[lang]["priv_file"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8").write(page_priv(lang))
        print("écrit", T[lang]["priv_file"])
    v = {"version": VERSION, "moteur": MOTEUR, "sha256": SHA256_GODOT, "url": SITE + "/#telecharger",
         "taille_mo": TAILLE_MO, "sha256_zip": SHA256_ZIP, "notes": notes()[:3]}
    with open(os.path.join(root, "version.json"), "w", encoding="utf-8") as f:
        json.dump(v, f, ensure_ascii=False)
        f.write("\n")
    print("écrit version.json")
    open(os.path.join(root, "sitemap.xml"), "w", encoding="utf-8").write(sitemap())
    print("écrit sitemap.xml")
