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

## Version 3 : identité AQ, rythme publicitaire (21 déc.) — à tester

La v2 (aplats or façon Futurpreneur) a été écartée : elle copiait leur style visuel. La v3 garde l'identité AQ et ne reprend que le rythme des pubs de référence.

**Identité AQ :**
- fond noir #231F20 avec l'arche en filigrane ;
- titres serif or, textes DM Sans ;
- filet or et signature « A F F A I R E S  Q U É B E C » ;
- volet or de nos Reels ;
- logo officiel en fin.

**Rythme des pubs de référence :**
- une idée par carte, de 1,5 à 2 s, calée sur le tempo (120 BPM) ;
- coupes franches sur le temps ;
- mot clé souligné d'un filet or qui pulse au rythme ;
- musique présente dès la 1re seconde ;
- appel à l'action encadré en fin ;
- 12 à 13 s, pour boucler.

| Pub | Fichier | Durée | Appel à l'action |
|---|---|---|---|
| A — Crédit | `v3/pub-a-credit-message.mp4` | 12 s | « Écris-nous PROJET » / ENVOIE-NOUS UN MESSAGE |
| B — Réseau | `v3/pub-b-reseau-reserver.mp4` | 13 s | RÉSERVER MON APPEL (1er appel offert) |
| C — Guide | `v3/pub-c-demarches-guide.mp4` | 13 s | TÉLÉCHARGER LE GUIDE (gratuit, PDF) |

Outil : `visuels/outils/pub.py` (cartes en JSON, voir l'en-tête du script).
