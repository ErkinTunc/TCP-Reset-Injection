# Tableau de bord Tkinter

## Lancement depuis PyCharm

1. Ouvrir le dossier racine du projet.
2. Sélectionner l'interpréteur Python du projet.
3. Exécuter `../src/ui/lab_gui.py`.
4. Aucune dépendance Python supplémentaire n'est nécessaire pour l'interface : Tkinter fait partie des distributions Python usuelles. Sur certaines distributions Linux, installer le paquet système `python3-tk`.

## Mode local

Dans l'onglet **Mode local** :
1. conserver `127.0.0.1` et le port `9000` ;
2. démarrer le serveur ;
3. démarrer le client ;
4. consulter les échanges dans le journal ;
5. arrêter les processus depuis le bouton dédié.

Le tableau de bord lance les scripts existants en sous-processus. Il ne modifie pas leur logique métier.

La démonstration FIN/RST locale existante est exécutée séparément. Sur macOS et Windows, le script historique ne lance que FIN ; le comportement RST local est conçu pour Linux.

## Mode laboratoire trois VM

### Prérequis
- A, B et M sont sur le réseau privé isolé du TP.
- Le même projet (ou une copie compatible) est présent sur les trois VM.
- `ssh` est disponible sur l'ordinateur qui exécute la GUI.
- L'authentification SSH par clé fonctionne sans demande interactive de mot de passe.
- Sur M : Scapy est installé et `sudo -n` autorise l'exécution du script sans saisie de mot de passe. À défaut, l'injection distante échouera et l'erreur sera affichée.
- Les adresses suivent la topologie du TP : A `10.10.0.10`, B `10.10.0.20`, M `10.10.0.30`.

### Configuration
Dans l'onglet **Laboratoire 3 VM**, adapter :
- les cibles SSH `utilisateur@adresse` ;
- le chemin absolu du dépôt sur chaque VM (le champ de chemin est commun : utiliser le même chemin sur A, B et M).

Le tableau de bord suppose que `src/tcp_server.py`, `src/tcp_client.py` et `src/rst_simulation.py` existent dans ce chemin.

### Déroulement
1. Tester les trois connexions SSH.
2. Démarrer le serveur B.
3. Démarrer le client A.
4. Capturer sur A avec Wireshark : `tcp.port == 9000`.
5. Désactiver les numéros de séquence relatifs et relever le port source client et l'ACK absolu d'un paquet A vers B.
6. Sur une session fraîche, sélectionner `wrong`, confirmer le réseau isolé et exécuter un seul RST sur M.
7. Vérifier l'état réel du client et du serveur ainsi que la capture.
8. Recommencer sur une nouvelle session avec `expected`.
9. Consulter les journaux A et B depuis le tableau de bord.

### Gestion des processus distants
Le tableau de bord démarre les services distants avec `nohup` et stocke leur PID dans `.tcp_lab_server.pid` ou `.tcp_lab_client.pid`. Utiliser les boutons d'arrêt correspondants avant de fermer les VM. Les journaux sont conservés dans `logs/server.log` et `logs/client.log`.

## Limites à connaître
- Le mode local n'est pas l'injection depuis un troisième hôte.
- La GUI ne peut pas garantir qu'un paquet a été accepté par la pile TCP distante.
- L'essai `wrong` utilise le comportement prévu par le script de simulation ; les piles TCP peuvent rejeter le segment ou envoyer un challenge ACK. Observer et documenter le résultat.
- La fermeture de la GUI arrête ses processus locaux, mais ne tue pas automatiquement les processus distants. Utiliser les boutons d'arrêt SSH.
- Le lancement distant utilise `python3` en dur dans les commandes SSH. Les VM doivent donc disposer de cette commande.
