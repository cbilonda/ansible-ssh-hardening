# Ansible SSH Hardening

Gestion centralisée et durcissement de l'accès SSH sur plusieurs machines Linux avec Ansible : création des utilisateurs, déploiement des clés, configuration OpenSSH sécurisée, protection par Fail2ban et rapport de conformité automatique.

Projet réalisé en lab (3 VM Kali Linux) dans le cadre de ma formation Bachelor Administrateur Systèmes et Réseaux, spécialisation Cybersécurité, à EFREI.

## Objectif

Appliquer les mêmes règles de sécurité SSH sur toutes les machines du parc, de façon reproductible, puis prouver que ces règles sont bien en place.

## Architecture du lab

| Machine | Rôle |
|---|---|
| `kali-1` | Contrôleur Ansible |
| `kali-2` | Cible (192.168.56.11 dans cet exemple) |
| `kali-3` | Cible (192.168.56.12 dans cet exemple) |

Les adresses IP, le nom d'utilisateur et la clé publique du dépôt sont des valeurs d'exemple. Adaptez-les dans `inventories/hosts.ini`, `group_vars/all.yml` et `files/keys/`.

## Ce que fait le projet

| Playbook | Rôle |
|---|---|
| `playbook-users.yml` | Crée le groupe `admins`, l'utilisateur autorisé, son dossier `.ssh` et déploie sa clé publique |
| `playbook-ssh.yml` | Installe OpenSSH et applique une configuration durcie depuis un template Jinja2 |
| `playbook-fail2ban.yml` | Installe Fail2ban et déploie la jail `sshd` (3 tentatives max, bannissement 600 s) |
| `playbook-checks.yml` | Déploie et exécute les scripts de contrôle Bash et Python sur les cibles |
| `playbook-conformite.yml` | Vérifie chaque règle de sécurité et génère un rapport horodaté |

### Configuration SSH appliquée

- `PermitRootLogin no` : connexion root interdite
- `PasswordAuthentication no` : authentification par clé uniquement
- `AllowUsers` : seuls les utilisateurs listés dans `group_vars/all.yml` peuvent se connecter
- `X11Forwarding no`

### Bonnes pratiques mises en œuvre

- **Validation avant application** : le template SSH est contrôlé par `sshd -t` (`validate:`) pour ne jamais déployer une configuration invalide qui couperait l'accès.
- **Handlers** : SSH et Fail2ban ne sont rechargés que si leur configuration a réellement changé.
- **Sauvegarde** de la configuration SSH d'origine avant modification.
- **Variables centralisées** dans `group_vars/all.yml` (port, seuil Fail2ban, durée de bannissement, utilisateurs).
- **Idempotence** : les playbooks peuvent être relancés sans effet de bord.

## Utilisation

Prérequis : Ansible sur le contrôleur, accès SSH initial aux cibles, utilisateur avec droits sudo.

```bash
cd ansible-ssh-hardening

# 1. Remplacer la clé publique d'exemple par la vôtre
cp ~/.ssh/id_ed25519.pub files/keys/adminuser.pub

# 2. Vérifier la syntaxe
ansible-playbook playbook-ssh.yml --syntax-check

# 3. Lancer dans l'ordre
ansible-playbook playbook-users.yml
ansible-playbook playbook-ssh.yml
ansible-playbook playbook-fail2ban.yml
ansible-playbook playbook-checks.yml
ansible-playbook playbook-conformite.yml
```

Le rapport est écrit dans `reports/`. Un exemple est disponible dans `docs/exemple-rapport-conformite.txt`.

> Gardez une session SSH ouverte pendant le lancement de `playbook-ssh.yml`, au cas où il faille corriger la configuration.

## Tests réalisés

| Test | Résultat attendu | Résultat |
|---|---|---|
| Connexion par clé avec l'utilisateur autorisé | Accès accordé | OK |
| `ssh root@cible` | `Permission denied` | OK |
| `ssh -o PubkeyAuthentication=no user@cible` | Refus (mot de passe désactivé) | OK |
| `fail2ban-client status sshd` | Jail active | OK |
| Scripts de contrôle sur un `login.log` de test | Alerte au-delà de 3 échecs, code retour 3 | OK |
| Rapport de conformité | Statut `CONFORME` sur les deux cibles | OK |

## Scripts de contrôle

`files/security_check.sh` et `files/security_check.py` analysent un fichier de logs de connexion et déclenchent une alerte quand le nombre d'échecs atteint le seuil (3). Ils utilisent des paramètres, des codes retour (0, 1, 2, 3), stdin/stdout/stderr et génèrent un rapport texte.

## Structure

```
.
├── ansible.cfg
├── group_vars/all.yml
├── inventories/hosts.ini
├── playbook-users.yml
├── playbook-ssh.yml
├── playbook-fail2ban.yml
├── playbook-checks.yml
├── playbook-conformite.yml
├── templates/        # sshd_config, jail.local, rapport
├── files/            # scripts de contrôle, logs de test, clé publique
├── reports/          # rapports générés
└── docs/             # exemple de rapport
```

## Pistes d'amélioration

- Passer en rôles Ansible (`roles/`) pour mieux réutiliser le code
- Chiffrer les variables sensibles avec Ansible Vault
- Ajouter un test automatique de bannissement Fail2ban
- Envoyer les logs d'authentification vers un SIEM (Wazuh)

## Ce que j'ai appris

- Automatiser le durcissement d'un service avec Ansible plutôt qu'à la main
- Sécuriser SSH sans se couper l'accès (validation, handlers, session de secours)
- Vérifier la conformité de façon automatique et produire une preuve exploitable
- Écrire des contrôles en Bash et en Python avec des codes retour exploitables
