#!/usr/bin/env bash
# security_check.sh : analyse un fichier de logs de connexion et alerte
# si le nombre d'échecs atteint le seuil fixé.
# Concepts utilisés : variables, condition, boucle, fonction, paramètre,
# codes retour, stdin/stdout/stderr, pipe, redirection vers un rapport.

set -u

# --- Variables ---
# En majuscules car ce sont des constantes de configuration du script.
SEUIL=3
RAPPORT="rapport.txt"
nom_script="${0##*/}"

usage() {
    printf 'Usage : %s fichier_de_logs\n' "$nom_script"
}

# --- Fonction ---
# Pipe : grep filtre les lignes FAILED, wc -l les compte.
compter_echecs() {
    local fichier="$1"
    grep -c '^FAILED' "$fichier"
}

# --- Fonction ---
# Renvoie 1 (comme un booléen "vrai" pour un code retour) si le seuil
# est atteint ou dépassé, 0 sinon.
seuil_atteint() {
    local echecs="$1"
    [[ "$echecs" -ge "$SEUIL" ]]
}

# --- Paramètre ---
# $# est le nombre d'arguments reçus par le script.
if [[ "$#" -ne 1 ]]; then
    printf 'Erreur : un fichier de logs est attendu.\n' >&2
    usage >&2
    exit 1
fi

fichier="$1"

# -f teste qu'il s'agit bien d'un fichier régulier existant.
if [[ ! -f "$fichier" ]]; then
    printf 'Erreur : le fichier %s est introuvable.\n' "$fichier" >&2
    exit 2
fi

echecs="$(compter_echecs "$fichier")"

# --- Redirection ---
# > crée (ou remplace) le rapport ; >> ajoute ensuite à la fin.
printf 'Rapport d’analyse de %s\n' "$fichier" > "$RAPPORT"
printf 'Date : %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" >> "$RAPPORT"
printf 'Nombre d’échecs : %s\n' "$echecs" >> "$RAPPORT"

# --- Boucle ---
# stdin : le fichier est lu ligne par ligne via la redirection < en fin de boucle.
while read -r statut utilisateur; do
    if [[ "$statut" == "FAILED" ]]; then
        printf 'Échec de connexion : %s\n' "$utilisateur" >> "$RAPPORT"
    fi
done < "$fichier"

# --- Condition + code retour ---
if seuil_atteint "$echecs"; then
    # stdout : message affiché à l'écran, et ajouté au rapport via tee -a.
    printf 'ALERTE : %s échecs de connexion (seuil : %s)\n' "$echecs" "$SEUIL" | tee -a "$RAPPORT"
    exit 3
fi

printf 'Aucune alerte : %s échec(s)\n' "$echecs" | tee -a "$RAPPORT"
exit 0
