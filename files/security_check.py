#!/usr/bin/env python3
"""
security_check.py
Analyse un fichier de logs de connexion et affiche une alerte
si le nombre de connexions échouées atteint le seuil fixé.

Utilisation : python3 security_check.py login.log
              cat login.log | python3 security_check.py -

Codes retour :
  0 = tout va bien (pas d'alerte)
  1 = il manque le paramètre (le fichier de logs)
  2 = le fichier de logs n'existe pas
  3 = alerte : trop d'échecs de connexion
"""

import os
import sys
from datetime import datetime

# ---------------------------------------------------------------
# Variables
# ---------------------------------------------------------------

# À partir de combien d'échecs on déclenche l'alerte
SEUIL = 3

# Le fichier dans lequel on écrit le rapport
RAPPORT = "rapport.txt"

# ---------------------------------------------------------------
# Fonctions
# ---------------------------------------------------------------

def lire_lignes(fichier):
    """Renvoie la liste des lignes du fichier.
    Si fichier vaut "-", on lit l'entrée standard (stdin), ce qui
    permet d'utiliser un pipe : cat login.log | python3 security_check.py -
    """
    if fichier == "-":
        return sys.stdin.read().splitlines()
    with open(fichier) as f:
        return f.read().splitlines()


def compter_echecs(lignes):
    """Compte le nombre de lignes dont le statut est FAILED."""
    echecs = 0
    for ligne in lignes:
        # On découpe la ligne en deux : le statut, puis le reste
        statut = ligne.split(" ")[0]
        if statut == "FAILED":
            echecs += 1
    return echecs


def verifier_seuil(echecs):
    """Renvoie 1 si le seuil est atteint ou dépassé, 0 sinon."""
    if echecs >= SEUIL:
        return 1
    return 0

# ---------------------------------------------------------------
# Programme principal
# ---------------------------------------------------------------

def main():
    # sys.argv = liste des paramètres. sys.argv[0] est le nom du script,
    # donc il doit y avoir exactement 2 éléments : le script + le fichier.
    if len(sys.argv) != 2:
        # file=sys.stderr envoie le message sur la sortie d'erreur (stderr)
        print(f"Usage : {sys.argv[0]} fichier_de_logs", file=sys.stderr)
        return 1

    fichier = sys.argv[1]

    # Si le fichier n'existe pas, erreur sur stderr et code retour 2
    if fichier != "-" and not os.path.isfile(fichier):
        print(f"Erreur : le fichier {fichier} est introuvable", file=sys.stderr)
        return 2

    lignes = lire_lignes(fichier)
    echecs = compter_echecs(lignes)

    # "w" crée le rapport (et l'efface s'il existait), "a" ajoute à la fin
    with open(RAPPORT, "w") as rapport:
        rapport.write(f"Rapport d'analyse de {fichier}\n")
        rapport.write(f"Date : {datetime.now()}\n")
        rapport.write(f"Nombre d'échecs : {echecs}\n")

        # Boucle : on parcourt le fichier ligne par ligne
        for ligne in lignes:
            statut, _, utilisateur = ligne.partition(" ")
            if statut == "FAILED":
                rapport.write(f"Échec de connexion : {utilisateur}\n")

        # Alerte si le seuil est atteint (print = stdout)
        if verifier_seuil(echecs) == 1:
            message = f"ALERTE : {echecs} échecs de connexion (seuil : {SEUIL})"
            print(message)
            rapport.write(message + "\n")
            return 3

        message = f"Aucune alerte : {echecs} échec(s)"
        print(message)
        rapport.write(message + "\n")
        return 0


# Le code retour de main() devient le code retour du script
if __name__ == "__main__":
    sys.exit(main())
