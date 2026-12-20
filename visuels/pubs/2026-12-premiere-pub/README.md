# Première pub sponsorisée — test de 3 appels à l'action

Trois Reels de 17 s environ, même accroche (« Tu veux démarrer ton entreprise au Québec ? ») et même promesse (« Notre spécialité : les entrepreneurs immigrants »). Chacun teste un problème courant et un appel à l'action différent.

| Pub | Problème | Appel à l'écran | Bouton Meta | Objectif de campagne | Prérequis |
| --- | --- | --- | --- | --- | --- |
| A `pub-a-credit-message.mp4` | Pas d'historique de crédit | « Écris-nous PROJET en message privé » | Envoyer un message | Messages (Instagram Direct et Messenger) | Quelqu'un répond aux messages le jour même (réponse type ci-dessous) |
| B `pub-b-reseau-reserver.mp4` | Aucun réseau en arrivant | « Parle-nous de ton projet. Le premier appel est offert. » | Réserver | Trafic ou prospects | Un lien de prise de rendez-vous en ligne |
| C `pub-c-demarches-guide.mp4` | Ne pas savoir par où commencer | « Télécharge le guide gratuit » | Télécharger | Prospects (formulaire Meta) | Le guide `assets/guide-entrepreneur-immigrant.pdf` accessible par un lien |

## Réglages proposés
- Même budget quotidien pour les 3 pubs, 7 jours, mêmes audiences.
- Placements : Reels Instagram et Facebook, stories.
- Catégorie spéciale : on parle de prêt et de banque ; Meta peut demander la catégorie « services financiers » (ciblage par âge et code postal limité). À vérifier à la création.
- Mesure : coût par message reçu (A), par rendez-vous réservé (B), par guide téléchargé (C).
- Limite du test : chaque pub change à la fois le problème et l'appel. Pour comparer seulement les appels, on refera ensuite le meilleur problème avec les 3 appels.

## Texte de la publication (commun)
Tu veux démarrer ton entreprise au Québec ? Chez Affaires Québec, notre spécialité, c'est d'accompagner les entrepreneurs immigrants : structurer ton projet, monter ton financement et t'ouvrir le bon réseau.

## Réponse type au mot « PROJET » (pub A)
Bonjour et merci pour ton message ! Ici l'équipe d'Affaires Québec.

Pour bien comprendre ton projet, peux-tu nous dire en quelques mots :
1. Quel type d'entreprise veux-tu démarrer ?
2. Où en es-tu : idée, plan d'affaires, recherche de financement ?
3. Es-tu déjà au Québec, ou tu prépares ton arrivée ?

Ensuite, on te propose un premier appel, offert, pour faire le point ensemble.

## Formulaire Meta (pub C)
Champs : prénom, courriel, pays de résidence, étape du projet (idée / plan / financement). Message de remerciement : « Merci ! Voici ton guide. L'équipe d'Affaires Québec te contactera pour faire le point sur ton projet, si tu le souhaites. »

## Version 2 : cartes cinétiques (20 déc.) — à tester en priorité

Retour : la v1 « manquait d'impact ». La v2 reprend ce qui marche dans les pubs Futurpreneur et Evol, dans la charte AQ :
- des aplats pleins qui alternent : noir, puis or ;
- un mot géant par carte : « d'arriver. », « personne », « immigrants. », « gratuit » ;
- des mots surlignés ;
- des coupes d'environ 1,5 s, poussées de droite à gauche ;
- un gros bouton d'action en pilule ;
- une musique 128 BPM présente dès la 1re seconde ;
- une durée de 12 à 13 s, faite pour boucler.

| Pub | Fichier | Durée | Bouton |
|---|---|---|---|
| A — Crédit | `v2/pub-a-credit-message.mp4` | 12,1 s | « Envoyer un message » (mot-clé PROJET) |
| B — Réseau | `v2/pub-b-reseau-reserver.mp4` | 13,4 s | « Réserver mon appel » (1er appel offert) |
| C — Guide | `v2/pub-c-demarches-guide.mp4` | 13,4 s | « Télécharger le guide » (gratuit, PDF) |

Outil : `visuels/outils/pub.py` (cartes en JSON, voir l'en-tête du script).
