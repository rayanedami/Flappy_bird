import pygame
import sys
import random
import asyncio
import platform

pygame.init()

# Fenêtre
LARGEUR = 400
HAUTEUR = 600
ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()

# Couleurs
BLEU = (135, 206, 235)
VERT = (0, 180, 0)
BLANC = (255, 255, 255)
NOIR = (0, 0, 0)
GRIS = (180, 180, 180)

# Polices
font = pygame.font.SysFont(None, 40)
grand_font = pygame.font.SysFont(None, 60)

# Charger l'oiseau
bird = pygame.image.load("bird.png").convert_alpha()
bird = pygame.transform.scale(bird, (50, 50))

# Charger ou créer le fond
try:
    background = pygame.image.load("Background.png").convert()
    background = pygame.transform.scale(background, (LARGEUR, HAUTEUR))
except:
    # Fond bleu simple si l'image n'existe pas
    background = pygame.Surface((LARGEUR, HAUTEUR))
    background.fill(BLEU)

# États
etat = "menu"

# Boutons
bouton_jouer = pygame.Rect(120, 250, 160, 60)
bouton_rejouer = pygame.Rect(100, 250, 200, 60)
bouton_quitter = pygame.Rect(100, 350, 200, 60)

# Paramètres du jeu
ESPACE = 180
SCORE_WIN = 100

def obtenir_difficulte(score):
    """Retourne la difficulté selon le score"""
    if score < 20:
        # Niveau 1: très lent et très spacieux
        return {"gravite": 0.20, "vitesse_tuyaux": 1.2, "espace": 220}
    elif score < 40:
        # Niveau 2: lent et spacieux
        return {"gravite": 0.28, "vitesse_tuyaux": 1.6, "espace": 200}
    elif score < 60:
        # Niveau 3: normal
        return {"gravite": 0.35, "vitesse_tuyaux": 2.0, "espace": 180}
    elif score < 80:
        # Niveau 4: rapide et serré
        return {"gravite": 0.42, "vitesse_tuyaux": 2.4, "espace": 160}
    else:
        # Niveau 5: très rapide et très serré
        return {"gravite": 0.50, "vitesse_tuyaux": 3.0, "espace": 140}


def creer_tuyau(score):
    hauteur = random.randint(100, 350)
    diff = obtenir_difficulte(score)
    espace = diff["espace"]

    haut = pygame.Rect(
        LARGEUR,
        0,
        60,
        hauteur
    )

    bas = pygame.Rect(
        LARGEUR,
        hauteur + espace,
        60,
        HAUTEUR - hauteur - espace
    )

    return [haut, bas]


def recommencer():
    global oiseau_x
    global oiseau_y
    global vitesse
    global score
    global tuyaux
    global passe

    oiseau_x = 100
    oiseau_y = 300
    vitesse = 0
    score = 0
    passe = False
    tuyaux = [creer_tuyau(0)]


recommencer()

async def main():
    global etat, oiseau_x, oiseau_y, vitesse, score, passe, tuyaux
    while True:
        # Événements
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return

            # MENU
            if etat == "menu":

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if bouton_jouer.collidepoint(event.pos):
                        recommencer()
                        etat = "jeu"

            # JEU
            elif etat == "jeu":

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        vitesse = -6
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    vitesse = -6

                if event.type == pygame.FINGERDOWN:
                    vitesse = -6

            # VICTOIRE
            elif etat == "victoire":

                if event.type == pygame.MOUSEBUTTONDOWN:

                    if bouton_rejouer.collidepoint(event.pos):
                        recommencer()
                        etat = "jeu"

                    if bouton_quitter.collidepoint(event.pos):
                        return

            # GAME OVER
            elif etat == "GAME OVER":

                if event.type == pygame.MOUSEBUTTONDOWN:

                    if bouton_rejouer.collidepoint(event.pos):
                        recommencer()
                        etat = "jeu"

                    if bouton_quitter.collidepoint(event.pos):
                        return

        # Afficher le fond
        ecran.blit(background, (0, 0))

        # ================= MENU =================
        if etat == "menu":

            titre = grand_font.render(
                "FLAPPY BIRD",
                True,
                NOIR
            )
            ecran.blit(titre, (60, 120))

            pygame.draw.rect(
                ecran,
                GRIS,
                bouton_jouer,
                border_radius=10
            )

            texte = font.render(
                "JOUER",
                True,
                NOIR
            )
            ecran.blit(texte, (145, 265))

        # ================= JEU =================
        elif etat == "jeu":
            
            # Obtenir les paramètres de difficulté
            diff = obtenir_difficulte(score)
            gravite = diff["gravite"]
            vitesse_tuyaux = diff["vitesse_tuyaux"]

            vitesse += gravite
            oiseau_y += vitesse

            bird_rect = pygame.Rect(
                oiseau_x,
                int(oiseau_y),
                50,
                50
            )

            ecran.blit(
                bird,
                (oiseau_x, int(oiseau_y))
            )

            for tuyau in tuyaux:

                haut = tuyau[0]
                bas = tuyau[1]

                haut.x -= vitesse_tuyaux
                bas.x -= vitesse_tuyaux

                pygame.draw.rect(
                    ecran,
                    VERT,
                    haut
                )

                pygame.draw.rect(
                    ecran,
                    VERT,
                    bas
                )

                if (
                    bird_rect.colliderect(haut)
                    or
                    bird_rect.colliderect(bas)
                ):
                    etat = "GAME OVER"

                if haut.x + 60 < oiseau_x and not passe:
                    score += 1
                    passe = True
                    
                    # Vérifier victoire
                    if score >= SCORE_WIN:
                        etat = "victoire"

            if tuyaux[-1][0].x < 220:
                tuyaux.append(creer_tuyau(score))
                passe = False

            if tuyaux[0][0].x < -60:
                tuyaux.pop(0)

            if oiseau_y < 0 or oiseau_y > HAUTEUR:
                etat = "GAME OVER"

            texte = font.render(
                f"Score : {score}/{SCORE_WIN}",
                True,
                BLANC
            )
            ecran.blit(texte, (10, 10))

        # ================= VICTOIRE =================
        elif etat == "victoire":

            texte = grand_font.render(
                "VICTOIRE!",
                True,
                NOIR
            )
            ecran.blit(texte, (40, 120))

            score_txt = font.render(
                f"Score : {score}",
                True,
                NOIR
            )
            ecran.blit(score_txt, (125, 190))

            pygame.draw.rect(
                ecran,
                GRIS,
                bouton_rejouer,
                border_radius=10
            )

            pygame.draw.rect(
                ecran,
                GRIS,
                bouton_quitter,
                border_radius=10
            )

            txt1 = font.render(
                "REJOUER",
                True,
                NOIR
            )

            txt2 = font.render(
                "QUITTER",
                True,
                NOIR
            )

            ecran.blit(txt1, (120, 265))
            ecran.blit(txt2, (135, 365))

        # ================= GAME OVER =================
        elif etat == "GAME OVER":

            texte = grand_font.render(
                "GAME OVER",
                True,
                NOIR
            )
            ecran.blit(texte, (55, 120))

            score_txt = font.render(
                f"Score : {score}",
                True,
                NOIR
            )
            ecran.blit(score_txt, (125, 190))

            pygame.draw.rect(
                ecran,
                GRIS,
                bouton_rejouer,
                border_radius=10
            )

            pygame.draw.rect(
                ecran,
                GRIS,
                bouton_quitter,
                border_radius=10
            )

            txt1 = font.render(
                "REJOUER",
                True,
                NOIR
            )

            txt2 = font.render(
                "QUITTER",
                True,
                NOIR
            )

            ecran.blit(txt1, (120, 265))
            ecran.blit(txt2, (135, 365))

        pygame.display.update()
        clock.tick(60)
        await asyncio.sleep(0)

if __name__ == '__main__':
    asyncio.run(main())
