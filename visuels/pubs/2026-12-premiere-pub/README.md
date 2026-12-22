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
| B — Réseau | `v3/pub-b-reseau-reserver.mp4` | 13 s | DEMANDER MON APPEL (1er appel offert, formulaire du site) |
| C — Guide | `v3/pub-c-demarches-guide.mp4` | 13 s | TÉLÉCHARGER LE GUIDE (gratuit, PDF) |

Outil : `visuels/outils/pub.py` (cartes en JSON, voir l'en-tête du script).

## Version 4 : leçons de la veille vidIQ (21 déc.) — version à lancer

Source des leçons : `aq/veille/2026-12-21-vidiq-reels-qui-cartonnent.md`. Même identité et même rythme que la v3. Ce qui change :

**Accroche ciblée (pubs B et C) :** « Tu viens d'immigrer ? Tu veux lancer ton entreprise au Québec ? ». La cible est nommée dès la 1re image, avec une formulation neutre (ni « immigrant » ni « immigrante »).

**Pub A, crédit :**
- mise en garde dès la 1re carte : « Tu viens d'immigrer ? Avant de demander un prêt, regarde ça. » ;
- personnage : « Voici Amina. Elle veut ouvrir son traiteur à Montréal », avec la mention « Personnage fictif » à l'écran. Ce n'est pas un témoignage.

**Fin de la pub A :** « Commente PROJET », avec un cadre « OU ÉCRIS-NOUS EN PRIVÉ ». Les commentaires renforcent la diffusion.
- **Réponse en commentaire :** « Merci ! On t'écrit en privé. »
- **Puis en message privé :** la réponse type et les 3 questions ci-dessus.

| Pub | Fichier | Durée |
|---|---|---|
| A — Crédit | `v4/pub-a-credit-message.mp4` | 14 s |
| B — Réseau | `v4/pub-b-reseau-reserver.mp4` | 13 s |
| C — Guide | `v4/pub-c-demarches-guide.mp4` | 13 s |

## Version 5 : pub A centrée sur Amina (21 déc.)

Retour : on n'avait pas le temps de s'identifier à Amina et on ne savait rien de son projet.

**Ce qui change dans `v5/pub-a-credit-message.mp4` (25 s) :**
- **Rythme :** les cartes d'Amina durent 2,5 à 3 s.
- **Son projet :** un service traiteur pour les bureaux du quartier, avec des recettes prêtes et des premiers clients.
- **Ses dessins :** 3 illustrations au trait or sur noir, générées avec vidIQ (36 crédits) et rangées dans `v5/illustrations/` : en cuisine, à la banque, sûre d'elle avec son dossier. La mention « Personnage fictif » est à l'écran.
- **Retour au spectateur :** « Structurer. Financer. Démontrer. », puis « Et toi ? C'est quoi ton projet ? », et la fin « Commente PROJET ».

**Pub B v5 (`v5/pub-b-reseau-reserver.mp4`, 24 s) :** c'est l'épisode 2 d'Amina, sur le thème « personne ne la connaît ».
- **Images :** 1 nouveau dessin vidIQ (12 crédits), `illustrations/amina-4-telephone.jpg`. Les deux autres viennent de la pub A.
- **Déroulé :**
  - « Ton produit est bon, mais personne ne te connaît ? » ;
  - Amina et son traiteur prêt ;
  - « Pas de réseau. Pas de contacts. Pas de clients. » ;
  - « On lui ouvre les bonnes portes » ;
  - « Et toi ? Qui doit te connaître ? » ;
  - « Le premier appel est offert » ;
  - RÉSERVER MON APPEL.
- **Ce qu'on ne promet pas :** aucun résultat client inventé, on s'en tient à ce qu'AQ fait vraiment.

**Pub C v5 (`v5/pub-c-demarches-guide.mp4`, 22,5 s) :** c'est l'épisode « par où commencer ? » d'Amina. Elle réutilise les dessins existants, sans crédit vidIQ.
- **Déroulé :**
  - « Tu veux te lancer, mais par où commencer ? » ;
  - Amina rêve d'ouvrir son traiteur ;
  - elle cherche en ligne : plan d'affaires ? financement ? permis ? ;
  - « Mille sites. Mille réponses. Aucun plan clair. » ;
  - notre spécialité ;
  - « On a tout réuni dans un guide gratuit » ;
  - le titre du guide ;
  - « Ton guide t'attend » ;
  - TÉLÉCHARGER LE GUIDE.

**Campagne v5 complète :** A (crédit), B (réseau) et C (guide), toutes avec Amina, personnage fictif.

**Pub C, fin modifiée :** « Commente GUIDE », avec le cadre « ON TE L'ENVOIE EN PRIVÉ » et « Gratuit, en PDF ». Il n'y a plus besoin de page de téléchargement : le PDF (`assets/guide-entrepreneur-immigrant.pdf`) part en message privé.
- **Réponse en commentaire :** « Merci ! On t'envoie le guide en privé. »
- **Message privé type :** « Bonjour ! Voici ton guide gratuit : Le guide de l'entrepreneur immigrant au Canada [PDF]. Tu as un projet en tête ? Dis-nous en deux lignes ce que tu veux lancer, on pourra t'orienter. »

**Pub B, fin modifiée :** le lien mène au formulaire « Demande de diagnostic » du site (https://affairesquebec.ca/#contact), pas à un agenda. La fin devient « DEMANDER MON APPEL » avec « Remplis le formulaire, on te rappelle. ». Bouton Meta : « Nous contacter ».
