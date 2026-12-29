# Routine hebdomadaire — lot de publications AQ

Exécutée automatiquement chaque jeudi vers 17 h 45 (heure de Montréal). Elle prépare les publications **du vendredi au jeudi suivants**. Rénald valide et programme ; **la routine ne publie jamais**.

## 0. Point de départ : fichiers du dépôt (consigne de Rénald du 2 novembre 2026, remplace le circuit Notion)

Contexte : cette routine choisit chaque semaine les thématiques (depuis le 21 nov. 2026) et produit les visuels ; **Hermès les publie ensuite automatiquement sur Facebook et Instagram, sans validation humaine.** Rien d'incertain ne doit donc rester dans un visuel ou une légende livrés : pas de « [À VÉRIFIER] » ; un chiffre non confirmé par une source officielle est retiré et noté dans les points à valider.

Entrée : `aq/thematiques/AAAA-MM-JJ.md` (date du lundi de la semaine ; format décrit dans `aq/thematiques/README.md`), écrit par la routine elle-même (voir ci-dessous). Chaque thématique a les champs Catégorie (Région, Valeur ajoutée, Cabinet), Territoire (Québec, Martinique, Europe francophone, Afrique francophone, Tous), Angle, Pistes de contenu, Statut (Proposée → Visuels en cours → Visuels prêts → Publiée ; « Publiée » est mis par Hermès, jamais par la routine).

**Depuis le 21 novembre 2026 (décision de Rénald), c'est cette routine qui choisit les thématiques** ; AQ Croissance (Hermès) ne les propose plus, il publie seulement.

Chaque semaine, **avant de créer quoi que ce soit** :
0. **Vérifier si la période couvre une fête ou un congé au Québec (section 3 sexies)** : si oui, adapter les thématiques à la période, sans terme religieux (« Bonnes fêtes »), et reporter les sujets prévus.
1. Ouvrir `aq/thematiques/AAAA-MM-JJ.md` (lundi de la semaine en cours) ; le créer s'il n'existe pas. Si Rénald y a écrit des thématiques « Proposée » **remplies** (angle et pistes), les produire telles quelles. Sinon (fichier absent, vide ou squelettes « À définir »), **choisir 3 thématiques** et les écrire dans le fichier au format de `aq/thematiques/README.md`, avec la mention « Thématique choisie par la routine visuels » :
   - **Région** : une région pas encore couverte (voir `visuels/reels-journal.md`, `visuels/semaines/*/README.md` ; déjà faites : Mauricie, Lanaudière, Montréal, Capitale-Nationale, Estrie), avec chiffres officiels trouvables par recherche web ;
   - **Valeur ajoutée** : un guide concret tiré des 6 sujets de `PLAN.md` (priorité réseau et accès au marché ; financement au plus 1 fois par semaine), vérifiable sur des sources officielles ;
   - **Cabinet** : Affaires Québec lui-même, uniquement avec des formulations déjà validées (méthode Structurer · Financer · Démontrer, parcours de `2026-S45/contenu/s45-03-parcours.json`, messages de `references/marque.md`) ; jamais d'offre, de forfait ou de cas client non confirmés ;
   - **OBLIGATOIRE chaque semaine : 3 Reels (section 3 quinquies) — Concept à importer, Région, Problématique d'entrepreneur immigrant ; le Reel « Concept à importer »** (idée d'entreprise qui marche ailleurs et qui pourrait marcher au Québec) : 40 s, motion design avec pictos (`reel.py`, type `picto`), sans voix off, 2 ou 3 phrases d'accroche, légende, 5 hashtags et commentaire épinglé ; dossier `concept/`. Varier les pays d'origine (déjà faits : France ×2, Kenya, France conciergerie) ; aucun chiffre non vérifié, aucune marque ni nom d'entreprise dans le visuel ; toujours une scène « ce qu'il faut adapter au Québec » (permis, normes, climat) et la fin « Tu veux le lancer ? Affaires Québec t'accompagne » ;
   - facultatif : l'épisode suivant d'une série en cours.
   Ne jamais reprendre un sujet déjà publié (`aq/journal.md`, `visuels/publie.md`).
2. Passer ces thématiques à **« Visuels en cours »**, commit et push.
3. Créer les visuels selon la catégorie, en suivant le reste de cette procédure (charte, sources, section 3 quater, langage clair, Reels variés, QA) :
   - **Région** : fiche région (carrousel avec chiffres officiels, organismes, appel « Prêt à démarrer dans [région] ? Contacte-nous ») et un Reel ;
   - **Valeur ajoutée** : guide concret (étapes, outils, organismes nommés), carrousel et story ou Reel ;
   - **Cabinet** : Affaires Québec lui-même (offre, méthode Structurer · Financer · Démontrer, équipe, appuis autorisés), post ou carrousel et story ; aucun nom de client sans accord noté dans PLAN.md.
   Territoire : Québec par défaut (heure de Montréal) ; Martinique, Europe ou Afrique francophone = public qui prépare un projet d'entreprise au Québec depuis ce territoire ; rien d'affirmé sur ces territoires sans source.
4. Ranger dans `visuels/semaines/AAAA-MM-JJ/` : `README.md` (programme et points à valider ; **le programme de publication est obligatoirement un fichier `programme.json`** : c'est la seule chose que lit le script de publication d'Hermès (`meta-publish.py`, depuis le 23 nov. 2026). Il cherche `visuels/semaines/<lundi de la semaine en cours>/programme.json` ; chaque publication va donc dans le `programme.json` **de la semaine de sa date** (une publication du lundi suivant va dans le dossier du lundi suivant, avec le chemin complet des fichiers). Format (modèle : `visuels/semaines/2026-11-23/programme.json`) : `{"semaine": "AAAA-MM-JJ", "fuseau": "America/Montreal", "publications": [{"date": "AAAA-MM-JJ", "heure": "HH:MM", "plateformes": ["instagram", "facebook"] ou ["instagram_story", "facebook_story"], "type": "carrousel" | "story" | "reel", "titre": "…", "fichiers": ["visuels/semaines/…/01.png", …], "legendes": "visuels/semaines/…/legendes.md", "statut": "à publier"}]}`. Fil à 18:30, stories à 18:45, au plus une publication de fil par jour, jamais une date déjà passée. Le même programme est recopié en tableau lisible dans le README (« ## Programme proposé »), puis un dossier par thématique (`region`, `valeur-ajoutee`, `cabinet`) avec les images numérotées (01.png, 02.png…), `reel.mp4` (réencodé vers 2,2 Mb/s s'il dépasse 15 Mo) et `legendes.md` (titres « Instagram », « Facebook », « LinkedIn », « Texte alternatif »). Les fichiers de travail (JSON, rendus intermédiaires) peuvent rester dans le dossier de semaine habituel (`visuels/2026-Sxx/`).
5. Sous chaque thématique du fichier de la semaine : ajouter « Dossier visuels : visuels/semaines/AAAA-MM-JJ/<dossier> » et passer le statut à **« Visuels prêts »**.
6. Ajouter une ligne à la fin de `aq/journal.md` : `date | AQ Croissance (routine visuels) | Publication | Fait | Visuels de la semaine du [date] | détail`. En cas de blocage : statut « Bloqué » ou « En attente de Rey » avec le motif ; les thématiques concernées restent « Visuels en cours » (Hermès ne publie alors rien).

Les bases Notion « 🎯 Thématiques de la semaine » et « 📒 Journal AQ » ne sont plus lues ni écrites par cette routine.

## 1. Préparer l'environnement
```
pip install -q pillow playwright numpy faster-whisper
apt-get install -y -q hunspell hunspell-fr   # correcteur fr_CA
git fetch origin claude/wonderful-bell-06kyk8 && git checkout claude/wonderful-bell-06kyk8 && git pull
```
Chromium est déjà installé (`/opt/pw-browsers/chromium`, utilisé par `visuels/outils/aq.py`). ffmpeg est dans le PATH.

## 2. Lire avant de produire
1. `visuels/PLAN.md` (charte, ligne éditoriale, visuels prévus, accords).
2. Le skill `.claude/skills/aq-creation-contenu/` (SKILL.md et `references/`).
3. `visuels/publie.md` : ce qui est déjà publié (ne jamais le reproposer ; tenir compte des écarts avec les programmes).
4. Les semaines déjà produites (`visuels/2026-S*/legendes.md`) pour ne pas se répéter et respecter les proportions des piliers.

## 3. Choisir le contenu de la période
- D'abord les visuels du `PLAN.md` dont la date tombe dans la période et qui ne sont pas bloqués (⛔).
- Compléter selon la trame du skill : au plus **1 publication de fil par jour et par plateforme**, 3 à 5 stories, 1 à 2 posts LinkedIn (vouvoiement).
- Respecter les piliers (30/30/20/20) et la **rotation des 6 sujets** de `PLAN.md` : réseautage et accès au marché en priorité, puis repreneuriat, régions et secteurs, ressources institutionnelles, démarrage. **Financement et crédit : au plus 1 contenu de fil par semaine.**
- Avant de choisir, compter les sujets des 4 dernières semaines (`publie.md`, `legendes.md`) et rattraper les sujets en retard.
- Placer les mots-clés de `PLAN.md` (« reprendre une entreprise Québec », « réseau d'affaires immigrant », « s'installer en région Québec ») dans les accroches et les légendes quand le sujet s'y prête.
- Dans `programme.md`, indiquer pour chaque contenu son sujet (1 à 6), et le décompte de la semaine.
- Chaque contenu apporte une valeur concrète et vérifiable (organismes, outils, programmes, étapes nommés).

## 3 bis. Vidéos face caméra (Rouba, Rénald)
- Au plus **1 vidéo face caméra par semaine**, en alternant Rouba et Rénald (pilier « Visages »).
- **Date de publication : au plus tôt le dimanche**, soit 3 jours après la livraison du jeudi, pour laisser le temps d'enregistrer. Jamais le vendredi ni le samedi qui suivent la livraison.
- Livrer pour chaque vidéo un fichier `script-<AAAA-MM-JJ>-<prénom>.md` dans le dossier du lot, avec :
  1. l'objectif et le message clé, en une phrase ;
  2. la durée cible (30 à 60 s) ;
  3. l'**accroche des 3 premières secondes**, à dire face caméra ;
  4. le texte complet, en phrases courtes, lisible au prompteur (environ 130 mots par minute) ;
  5. les consignes de tournage : vertical 9:16, face à une fenêtre, fond neutre (sans bleu), téléphone à hauteur des yeux, regarder l'objectif, 2 prises ;
  6. la date limite d'envoi de la vidéo (la veille de la publication) ;
  7. la légende Instagram/Facebook (et LinkedIn si pertinent).
- Fournir aussi la **couverture du Reel** (texte seul si aucune photo n'est disponible).
- Dans `programme.md` et dans le message final, mettre en tête : « Vidéo à tourner : <sujet>, par <prénom>, à envoyer avant le <date> ».
- Quand la vidéo brute arrive (déposée dans la session) : `python3 visuels/outils/montage.py brute.mp4 finale.mp4 --nom "Rouba Hamadi" --fonction "Cofondatrice et présidente" --script script-<date>-<prénom>.md` (le script lu guide la transcription ; `--modele medium` si le son est difficile). Le script recadre en 1080 × 1920, transcrit en français sur place (faster-whisper ; la vidéo ne sort pas de l'environnement), coupe les silences de plus de 0,6 s (détectés dans le son), incruste les sous-titres (mot prononcé en or, au-dessus des 250 px du bas), ajoute le bandeau « L'ÉQUIPE » et le carton de fin.
- **Relire `finale.srt`** : la transcription se trompe surtout sur les noms propres (organismes, programmes, sigles). Corriger les mots dans `finale-mots.json`, puis relancer avec `--mots finale-mots.json`.
- Regarder des images clés (début avec bandeau, milieu, carton de fin) avant de livrer, et fournir la couverture.

## 3 ter. Varier les Reels en motion design
- Moteur : `visuels/outils/reel.py`. Formes disponibles : `titre`, `pile`, `compteur` (chiffre qui défile), `liste` (cases cochées dans une seule scène), `machine` (question tapée puis réponse), `mythe` (idée reçue barrée puis la réalité), `picto` (icône or tracée trait par trait : camion, carte, village, route), `logo`. Transitions : `volet`, `fondu`, `glisse`, `cercle`, `coupe`. Exemple complet : `visuels/outils/exemples/reel-formes.json`.
- **Reel vidéo** (vrais plans) : `visuels/outils/reel_video.py scenario.json sortie.mp4`. Plans libres de droits (Mixkit, Pexels) ou tournés par l'équipe, dans `visuels/<semaine>/clips/`, étalonnage chaud, lent zoom, textes animés, transitions xfade variées, carton de fin AQ. Exemple : `2026-S42/contenu/s42-reel-repreneuriat.json`. Jamais de visuel « lifestyle » ni de gros plan de visage d'inconnu ; noter la source de chaque plan dans `sources.md`. Alterner Reel vidéo et Reel en motion design.
- **Reels sans voix off** (choix de Rénald, 5 nov. 2026) : texte à l'écran et musique seulement. Ne pas utiliser `visuels/outils/voix.py` sauf demande explicite ; une voix enregistrée par l'équipe reste possible si elle est fournie.
- **Audit des accroches (29 déc. 2026)** : avant le rendu, passer l'accroche de chaque Reel (1re image) et la slide 1 de chaque carrousel au **mode audit** du skill `.claude/skills/viral-hooks/`. Il cherche 4 défauts : sujet trop tardif, phrase confuse, « pas pour moi », aucune tension. Corriger chaque défaut signalé, sans chiffre inventé.
- **Phrases d'accroche (consigne de Rénald, 23 nov. 2026)** : chaque Reel utilise **2 ou 3** de ces 6 phrases, adaptées au sujet, et pas toujours les mêmes d'un Reel à l'autre (noter lesquelles dans `reels-journal.md`) :
  1. « Imagine la scène… » (ouverture : mettre le spectateur dans la situation) ;
  2. « Voilà pourquoi ça te concerne… » (lien avec sa vie ou son projet) ;
  3. « Et toi, tu ferais quoi ? » (question, avant la fin) ;
  4. « Pour résumer… » (récapitulatif) ;
  5. « Voilà ce que je veux que tu retiennes… » (le message clé) ;
  6. « Dis-moi ce que tu as retenu, en commentaire. » (appel à réagir, juste avant le logo).
  Tutoiement sur Instagram. Les formes `machine` (surtitre + question tapée) et `titre` s'y prêtent bien. Reprendre la phrase 3 ou 6 dans la légende Instagram pour inviter aux commentaires.
- Chaque Reel dure de 15 à 25 s (sauf format demandé, ex. « Concept à importer » en 40 s), mélange **au moins 3 formes différentes** et **au moins 2 types de transitions**, sans enchaîner plus de 2 scènes de la même forme.
- **Changer de forme d'ouverture à chaque Reel** (ex. : idée reçue, puis chiffre clé, puis question tapée, puis checklist). Le format « titre puis titre puis titre » ne doit pas revenir deux fois de suite.
- Consigner chaque Reel dans `visuels/reels-journal.md` (date, sujet, forme d'ouverture, formes et transitions utilisées) et le lire avant d'en concevoir un nouveau.
- Alterner les semaines : Reel en motion design ou vidéo face caméra en vedette.

## 3 quinquies. Les 3 Reels de la semaine, écrits en récit (consigne de Rénald, 1er déc. 2026)

**Chaque semaine, 3 Reels** (motion design, sans voix off, 2 ou 3 phrases d'accroche de la section 3 ter) :
1. **Concept à importer** (idée d'entreprise qui marche ailleurs), dossier `concept/` ;
2. **Région** (le Reel de la fiche région), dossier `region/` ;
3. **Problématique d'entrepreneur immigrant, avec sa résolution**, dossier `probleme/`. Sujets possibles : pas d'historique de crédit au Canada ; expérience étrangère non reconnue par la banque ; aucun réseau en arrivant ; fiscalité inconnue (TPS, TVQ, impôts) ; codes culturels des affaires au Québec ; trouver un local ou un premier client. **Résolution « sans nous rendre inutile »** : montrer le problème, l'erreur fréquente et 2 ou 3 premiers pas concrets et vérifiables (organisme ou programme officiel), puis dire clairement que la partie complexe (structurer le dossier, monter le financement, ouvrir le bon réseau) est ce qu'Affaires Québec fait avec l'entrepreneur. Ne jamais livrer la méthode complète (contenu détaillé d'un plan d'affaires, montage financier pas à pas).

**Un style visuel différent pour chacun des 3 Reels (consigne de Rénald, 1er déc. 2026)** :
- **Région → Reel vidéo** avec de vrais plans (`outils/reel_video.py`, modèle `2026-S43/contenu/s43-reel-lanaudiere.json`) : paysages, villes, commerces, mains au travail, plans Mixkit « Stock Video Free License » uniquement (source notée dans `sources.md`), jamais de gros plan de visage d'inconnu, bleus désaturés, carton de fin AQ ;
- **Concept à importer → motion design à pictos** (`outils/reel.py`, type `picto`), or #E6AD19 (`AQ_OR=E6AD19`) ;
- **Problématique → style « conversation »** (`outils/reel.py`, type `messages`) : l'échange (avec une banque, un client, un organisme…) s'affiche en bulles comme sur un téléphone, puis la bascule et la résolution en scènes `titre`, `liste` ou `machine`, et le logo. La conversation est une mise en scène, jamais présentée comme un vrai échange client.

**Écrire en récit, pas en fiche d'information.** Structure en 5 temps :
1. **Accroche-tension** (8 mots au plus, lisible dès la 1re image, ouvre une question sans y répondre) ;
2. **Situation** : « tu » ou un personnage d'exemple présenté comme tel (« Prenons Samir, il arrive de Tunis… ») ;
3. **Obstacle ou erreur** (ce qui bloque, ce qu'on croit à tort) ;
4. **Bascule** (ce qui change tout) ;
5. **Résolution et appel** (premiers pas, rôle d'Affaires Québec, « Envoie ça à quelqu'un qui… »).
Jamais de témoignage inventé présenté comme réel, jamais de nom de client, aucun chiffre inventé : le récit sert la forme, les faits restent sourcés.

**Les 5 axes à vérifier sur chaque Reel** (sources : Instagram/Mosseri 2025 ; Berger et Milkman 2012 ; Green et Brock 2000 ; Loewenstein 1994 ; Meta) :
- **Récit** (structure ci-dessus) ;
- **Émotion à forte activation** : surprise, émerveillement, inquiétude utile ; pas de ton neutre ;
- **Envie de partager** : un contenu qu'on envoie à quelqu'un, avec l'invitation « Envoie ça à… » à la fin et dans la légende ;
- **3 premières secondes** : accroche lisible dès la 1re image (le moteur `reel.py` démarre la 1re scène avec 1 s d'avance) et qui ouvre une question ; le chiffre le plus fort en ouverture quand il existe ;
- **Humain sans caméra** (personne ne se filme pour l'instant) : récit à la 2e personne, format conversation (messages, notes de téléphone) présenté comme mise en scène, plans de mains ou de lieux sans visage d'inconnu.

**Mesure** : demander à Hermès, pour chaque Reel publié, la durée moyenne de visionnage, les « j'aime » par personne touchée et les envois par personne touchée ; les consigner dans `reels-journal.md`.

## 3 quater. Affaires Québec dans chaque contenu (demande de Rénald, 13 octobre 2026)

Chaque contenu qui liste des ressources ou des organismes (« qui contacter », « à qui parler », « par où commencer ») cite **aussi Affaires Québec**, avec ce qu'AQ apporte concrètement : structurer le projet, monter le financement, ouvrir le réseau (mises en relation). Concrètement :
- une ligne « Affaires Québec » dans la slide des ressources ou des organismes (en 1re ou en dernière position) ;
- la dernière slide et la fin des Reels nomment Affaires Québec (« Affaires Québec t'accompagne », « On connaît le terrain »), pas seulement « on » ;
- la légende contient une phrase sur ce qu'AQ fait pour ce sujet, en plus du renvoi au webinaire ou à l'appel de cadrage ;
- appuis de crédibilité autorisés (faits validés du skill) : Rénald, ancien commissaire industriel à IDÉ Trois-Rivières (utile pour la Mauricie) ; Rouba, ancienne conseillère puis directrice générale d'Entreprendre ici ; collaborations avec le MEIE, la Ville de Montréal et le MIFI. Jamais de nombre d'années ni de nom de client sans accord noté dans PLAN.md.
Les organismes publics restent présentés comme des portes d'entrée gratuites : AQ s'ajoute, il ne les remplace pas.

## 3 sexies. Périodes de fêtes au Québec (consigne de Rénald, 21 déc. 2026)

Avant de choisir les thématiques, regarder si la période couvre une fête ou un congé au Québec. Si oui, **les contenus de cette période s'adaptent à la fête** : le sujet Affaires Québec reste (réseau, méthode, cabinet), mais l'angle, l'accroche et la fin parlent de la période. Les sujets « froids » prévus (fiche région, problématique) sont reportés à la semaine suivante, sans être perdus : les noter dans le `programme.json` de la semaine de report.

Ton : **jamais de terme religieux**. On écrit « Bonnes fêtes », « le temps des Fêtes », « Bonne année », jamais « Joyeux Noël » ni « Pâques ». Pas de sapin, d'étoile, de crèche ni de symbole religieux dans les visuels.

Repères (vérifier les dates exactes chaque année) :
- **Temps des Fêtes** (du 24 décembre au 2 janvier) : réseau et vœux, bilan de l'année, « Bonnes fêtes », puis « Bonne année » le 31 décembre ou le 1er janvier ; reprise des sujets habituels la première semaine de janvier.
- **Long congé du printemps** (vendredi et lundi autour de Pâques) : parler de « long congé », sans terme religieux.
- **Journée nationale des patriotes** (lundi qui précède le 25 mai) : long congé, sans prise de position politique.
- **Fête nationale du Québec** (24 juin) : fierté d'entreprendre au Québec, « Bonne Fête nationale ».
- **Fête du Canada** (1er juillet) : souvent jour de déménagement au Québec ; angle local (bail, local commercial) possible.
- **Fête du Travail** (premier lundi de septembre) : rentrée, relance des projets.
- **Action de grâce** (deuxième lundi d'octobre) : remerciements aux partenaires.

Report en cours : **Chaudière-Appalaches** (carrousel et Reel vidéo) et le Reel **« Signer son premier bail commercial »** sont programmés du 5 au 7 janvier 2027 (`visuels/semaines/2027-01-04/programme.json`) ; ne pas les refaire.

## 4. Produire
- Contenu en JSON dans `visuels/<semaine>/contenu/`, rendu avec `python3 visuels/outils/aq.py rendre <json>` ; Reels avec `visuels/outils/reel.py`.
- Le rendu doit afficher `OK` partout. Regarder ensuite **chaque** image (et des images clés des Reels) : le contrôle automatique ne remplace pas l'œil.
- Correcteur : `hunspell -i utf-8 -d fr_CA -l` sur tous les textes et légendes.
- **Langage clair** (demande de Rénald, 26 octobre 2026) : écrire selon `.claude/skills/aq-creation-contenu/references/langage-clair.md`, puis lancer `python3 visuels/outils/clair.py visuels/<semaine>/contenu/*.json visuels/<semaine>/legendes.md`. Corriger chaque alerte (phrase trop longue, sigle non développé, slide trop chargée) ou noter dans les points à valider pourquoi elle est acceptable. Ajouter dans `legendes.md` un « Texte alternatif » (1 ou 2 phrases) par publication.
- Légendes dans `legendes.md`, sources dans `sources.md`, planche `apercu.png` régénérée.

## 5. Livrer
1. Dossier `visuels/<semaine>/publication/<AAAA-MM-JJ>/` (date du vendredi) : un sous-dossier par jour et par plateforme, images numérotées, `legende.txt`, et `programme.md` (heure, plateforme, fichier, légende, gestes à faire dans l'appli).
2. Un zip de ce dossier (ignoré par git).
3. Commit et push sur `claude/wonderful-bell-06kyk8`.
4. Envoyer à Rénald (SendUserFile, statut « proactive ») : le zip, `apercu.png` et `programme.md`.
5. Message final de 10 lignes maximum : ce qui est prêt, puis **au plus 5 points à valider** (chiffres, accords, photos manquantes).
6. Exporter une copie .jpg de chaque .png dans le dossier de la semaine (qualité 92, fond opaque) — l'API Instagram n'accepte que le JPEG.

## Règles d'autonomie
**La routine décide seule :** sujets, textes, mise en page, ordre et horaires proposés, dans le cadre ci-dessus.

**Elle signale sans bloquer :** tout chiffre ou critère de programme (Rénald le vérifie avant de publier), les sujets proches de l'immigration (statut, permis).

**Elle ne fait jamais :**
- publier, programmer ou répondre sur un réseau social ;
- nommer un client ou citer un témoignage sans accord noté dans `PLAN.md` ;
- inventer un chiffre, une date ou une citation ;
- donner un avis individuel juridique ou d'immigration (toujours « selon ta situation, valide avec un conseiller ») ;
- générer ou retoucher une photo de personne, redessiner le logo, sortir de la charte ;
- mentionner l'inscription au webinaire après le 23 octobre 2026.

**Si quelque chose bloque** (photo, accord, source introuvable) : produire tout le reste, et lister le manque dans le message final.
