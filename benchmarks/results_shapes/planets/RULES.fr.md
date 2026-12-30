# Les règles, écrites avant de regarder

Quatre feuilles de travail, copiées telles quelles (d'où l'absence d'accents), avec
l'heure où chaque règle a été écrite. Les résultats sont dans `README.md`.

- **La première** porte sur la masse de l'étoile et la forme de la formule. Ses
  mesures faites avec Gaia ont été faussées par une étoile : la troisième dit
  pourquoi et les refait.
- **La deuxième** porte sur les métaux : retardent-ils le gonflement ?
- **La troisième** refait le test de la masse de l'étoile, puis teste sa température.
- **La quatrième** demande si la lumière bleue et ultraviolette suffit à expliquer
  l'effet de cette température.

---

# La loi des planetes geantes est-elle solide ? Regles ecrites le 30 decembre 2026 a 5 h 28, avant de regarder

Loi trouvee par gp-elite sur 511 planetes : R = 1,0126 + 0,605 S M^(-1/3) exp(-3,244 Z^(1/2) / T^3)
(R, M en Jupiter ; T en milliers de K ; S masse de l'etoile en Soleils ; Z = 10^[Fe/H]).
Deja vu avant d'ecrire : sur les 511, exposants laisses libres S^(0,86 +- 0,14), M^(-0,30 +- 0,04), Z^(0,53 +- 0,13), T^(3,3 +- 0,6) ;
R2 0,654 avec S, 0,622 sans ; sur 138 autres planetes, RMS 0,0644 avec S, 0,0682 sans.
PAS encore regarde : le lien avec l'instrument de decouverte, le rayon ou l'age de l'etoile, les mesures multiples, les dates.

Forme etudiee partout : R = a + b S^q M^(-1/3) exp(-c Z^(1/2) / T^3), avec a, b, c, q ajustes (moindres carres sur R).
Incertitudes : reechantillonnage des etoiles, 2000 tirages, intervalle a 95 %.

## A. Question principale : un biais de detection ?
Depuis le sol, on ne voit que les transits profonds, donc, autour des grosses etoiles, seulement les grosses planetes. Cela fabrique un faux lien R-S.
Les telescopes spatiaux (Kepler, K2, TESS, CoRoT) voient des transits bien moins profonds : le biais y est presque nul.
Mesure : q sur les planetes decouvertes depuis l'espace, et q sur celles decouvertes depuis le sol.
- « reel, pas un effet de detection » : borne basse de q(espace) > 0 ET, en validation croisee dans l'espace seul, S diminue la RMS (intervalle < 0).
- « biais de detection » : l'intervalle de q(espace) contient 0 ET sa borne haute est sous q(sol).
- sinon : « non tranche ».
Complement : dans l'echantillon au sol, vraisemblance tronquee a la profondeur minimale visible (R > R_etoile racine(d0), d0 = 1er, puis 5e centile des profondeurs) : q baisse-t-il ?

## B. Une erreur de mesure commune ?
Le rayon de la planete est un multiple de celui de l'etoile, lui-meme lie a sa masse par les modeles : une erreur sur S se retrouve dans R (et dans M, en S^(2/3)).
Mesure 1 : planetes publiees plusieurs fois (table `ps` de l'archive) : pente de ln R selon ln S entre les publications d'une meme planete, et dispersion de S.
Mesure 2 : simulation. On part de la forme SANS S, on ajoute ces erreurs communes, et on regarde le q qui en sort. « Explique » si q(simule) atteint la moitie de q(observe).
Mesure 3, si accessible : masses d'etoiles homogenes et independantes (Gaia ou autre catalogue) a la place de celles de l'archive.

## C. S remplace-t-elle une autre grandeur ?
Candidates V : rayon, temperature, densite, gravite, luminosite et age de l'etoile ; periode de l'orbite.
Pour chaque V : forme avec V^v seul, avec S^q seul, avec les deux. Validation croisee en 10 paquets par etoile, repetee 5 fois. Sur les planetes ou V est connue.
« S tient » contre V si l'ajout de S a la forme avec V diminue la RMS (intervalle < 0).

## D. Temperature refaite de facon homogene : T = T_etoile racine(R_etoile / 2a), a par la loi de Kepler. q change-t-il ?

## E. Prevision dans le temps : constantes ajustees sur les decouvertes jusqu'a 2018, jugees sur celles de 2019 et apres.
Contre : droite en T ; la meme forme sans S ; relations publiees (Sestovic 2018, Edmondson 2023, Thorngren 2021 dans son domaine).

## F. La forme exacte est-elle fixee ? Voisines avec autant de constantes (exposants de M, Z, T ; place de Z ; autres courbes de saturation) : combien a moins de 6 points de BIC ?

Une seule reponse compte pour « le role de S est reel » : A et B et C ensemble. Tout est rapporte, quel que soit le resultat.

## G. Ajoute a 5 h 46, avant de regarder : la metallicite retarde-t-elle le gonflement ?
La loi dit plus que « les planetes des etoiles riches en metaux sont plus petites » (connu, Thorngren 2021 : meme baisse pour toutes les chaudes).
Elle dit : aucun effet pour les froides, un effet maximal au moment ou le gonflement s'allume (vers 1300 a 2000 K), un effet plus faible au-dela.
Mesure : pente de ln R selon [Fe/H], a masse et temperature egales, dans cinq tranches de temperature (< 1000, 1000-1300, 1300-1600, 1600-2000, > 2000 K).
Modeles compares, meme base R = a + b M^(-1/3) exp(-c/T^3), une constante de plus chacun :
 (u) R multiplie par 10^(e [Fe/H]) partout ; (h) seulement le gonflement multiplie par 10^(e [Fe/H]) ; (l) c multiplie par 10^(e [Fe/H]) : la loi.
« Le retard est soutenu » si (l) bat (u) ET (h) de plus de 6 points de BIC sur les 511, ET si (l) predit mieux que (u) les 402 planetes gardees a part.

## H. Ajoute a 5 h 48, avant de regarder : le catalogue Gaia DR4 (publie le 2 decembre 2026)
Il donne masse, rayon, temperature et age de presque toutes les etoiles, mesures de la meme facon, sans passer par la planete.
S = mass_flame (table ap_xp) ; a defaut mass_flame_spec (ap_rvs) dans une seconde passe, separee.
H1. Rayon de l'archive, S de DR4 : q et validation croisee, pour toutes, espace, sol. Meme regle qu'en A :
    « reel » si, dans l'espace, borne basse de q > 0 ET l'intervalle de la RMS est < 0.
H2. Rayon de planete refait : rapport des rayons du transit x rayon DR4 de l'etoile ; S de l'archive (erreurs separees), puis de DR4.
H3. S, temperature ou age de l'etoile ? Meme comparaison qu'en C, avec les valeurs de DR4 : laquelle garde son role quand les autres sont la ?
H4. Tout refait avec DR4 (R, T, M, S) : la loi sans S garde-t-elle ses constantes, et la dispersion baisse-t-elle ?

---

# Les metaux de l'etoile retardent-ils le gonflement ? Regles ecrites le 30 decembre 2026 a 6 h 28, avant de regarder

Deja vu : sur 451 planetes refaites avec Gaia DR4, le modele « retard » bat le modele « meme baisse partout » de 6 points de BIC avec les metallicites
de l'archive, de 0 a 1 point avec celles de Gaia DR4 ; sur les 511 aux valeurs de l'archive, de 1 point. Rien n'est tranche.
Deja connu ailleurs : une baisse d'environ -0,06 dex de rayon par dex de [Fe/H] pour les Jupiters chauds (Enoch 2012, Thorngren 2021).

## Donnees : ce qui change
- Metallicite (choix fait sur les etoiles seules, sans regarder un seul rayon). Bruit mesure en croisant trois sources sur 271 etoiles :
  SWEET-Cat homogene < 0,04 dex, archive 0,11, Gaia DR4 0,16 (jusqu'a 0,5 pour les etoiles faibles).
  On prend SWEET-Cat homogene s'il existe ; sinon la moyenne ponderee de l'archive et de Gaia, ramenees a l'echelle de SWEET-Cat ;
  puis la valeur attendue compte tenu du bruit (retrecie vers la moyenne), pour ne pas affaiblir les pentes.
- Rayon, temperature et masse refaits avec Gaia DR4 des que le rapport des rayons est connu (transit), sinon rapport de l'archive R_planete / R_etoile
  quand les deux viennent de la meme publication. Echantillon : les 649 planetes geantes, y compris les 138 moins bien mesurees, ponderees par leur erreur.

## Modele
ln R = e ln10 F + ln[ a M^q0 + b M^(-p) g(T / 10^(d F)) ],  F = [Fe/H],  g(T) = 1 / (1 + (T0/T)^n).
e : baisse partout. d : retard (T0 multiplie par 10^(d F)). Residus : loi de Student a 4 degres de liberte, dispersion propre + erreur de mesure.
Tous les parametres libres a la fois. Une erreur d'echelle sur le rayon des etoiles liee aux metaux ne peut toucher que e, pas d : elle ignore la temperature de la planete.

## Test principal : d, avec e libre. Intervalle a 95 % par reechantillonnage des etoiles (1000 tirages).
- « retard soutenu » : l'intervalle de d est au-dessus de 0.
- « retard ecarte » : l'intervalle contient 0 et exclut 0,09, la valeur que prend d quand le retard agit seul (premiers essais).
- sinon « non tranche », et on dit combien de planetes il faudrait.
Avant de regarder d : simulations avec les vraies masses, temperatures et metallicites, sous « partout » (e=-0,05, d=0) et sous « retard » (e=0, d=0,09),
pour savoir ce que ces donnees peuvent distinguer.

## Controles (le verdict ne tient que si le signe de d resiste a tous)
1. Autres courbes d'allumage : exp(-c/T^3), 1-exp(-T^5/c). 2. Metallicites SWEET-Cat homogenes seules. 3. Valeurs de l'archive seules. 4. Espace, sol.
5. Sans les planetes au-dela de 2200 K ; sans celles au-dela de 4 Jupiter. 6. Masse de l'etoile ajoutee au gonflement. 7. A la place du retard, seulement l'amplitude (b multiplie par 10^(h F)).

## Description : pente de ln R selon F dans cinq tranches de temperature, face a ce que prevoit chaque modele.

## Resultat du test principal (6 h 31) : d = 0,050 [-0,017 ; 0,128], e = -0,033 [-0,070 ; 0,003]. Non tranche.
Les simulations faites avant disaient : ecart-type attendu de d 0,031, retard de 0,09 vu 83 fois sur 100.

## Replique independante, ecrite a 6 h 31, avant de la regarder : les Saturnes chauds
Planetes de 0,1 a 0,36 masse de Jupiter (32 a 115 Terres), jamais utilisees dans cette etude. Memes regles : transit, masse connue a mieux que 50 %, rayon a mieux que 20 %,
memes trois sources de metallicite avec les memes calibrages, rayon, temperature et masse refaits avec Gaia DR4, meme modele, meme test sur d avec e libre.
D'abord les simulations (ce que cet echantillon peut voir), puis la mesure.
Verdict d'ensemble : moyenne des deux d ponderee par l'inverse de leur variance. « Retard soutenu » si son intervalle a 95 % est au-dessus de 0 et si les deux signes sont positifs.

---

# La masse de l'etoile, deuxieme passe. Regles ecrites le 30 decembre 2026 a 6 h 53, avant de regarder

## Pourquoi
En nettoyant les scripts, une fragilite est apparue dans la verification de 5 h 28 : la chute de l'exposant de S (0,84 avec l'archive, 0,33 avec Gaia DR4)
vient surtout d'une seule planete, OGLE-TR-56 b, dont Gaia mesure mal l'etoile (rayon 2,37 Soleils contre 1,36). Sans elle : 0,58.
Avec le modele du second protocole, qui resiste aux mesures aberrantes (635 planetes) : 0,53 [0,15 ; 0,97] ; depuis l'espace 0,30 [-0,98 ; 0,88] ; depuis le sol 0,55 [0,09 ; 1,31].
Deja vu aussi : sources separees, 0,41 [0,17 ; 0,66] (rayon Gaia, masse de l'archive) et 0,72 [0,31 ; 1,03] (l'inverse).
La phrase « avec Gaia l'exposant tombe a 0,33 » ne peut donc pas rester telle quelle. Reste le biais du sol, qui fabrique a lui seul environ 0,5.

## Ce qui n'a pas ete fait : mettre ce biais dans le modele
Toutes les planetes ensemble, une seule loi, et pour celles trouvees depuis le sol une probabilite d'etre vues selon la profondeur du transit :
p = 1 / (1 + exp(-(profondeur - d50) / w)), avec d50 et w ajustes en meme temps que la loi. La vraisemblance de chaque planete du sol est divisee par la probabilite
moyenne d'en voir une (integrale sur le rayon). Depuis l'espace : aucune perte. « Autre » : comme le sol.
Loi : celle du second protocole (allumage logistique, puissance de la masse, baisse avec les metaux e), le gonflement multiplie par S^s. Residus de Student, 4 degres.

## Controle de la methode, avant la mesure
Planetes simulees avec s = 0 puis s = 0,5, tamisees comme au sol : la methode doit rendre 0 puis 0,5 (a 0,1 pres), et l'intervalle a 95 % contenir la verite 90 fois sur 100 au moins.

## Test : s, avec les sources separees (erreurs non partagees)
(1) rayon et temperature de Gaia, masse de l'etoile de l'archive ; (2) rayon et temperature de l'archive, masse de l'etoile de Gaia. Reechantillonnage des etoiles, 500 tirages.
- « la masse de l'etoile compte » : borne basse de s > 0 dans (1) ET dans (2), et s > 0 dans l'espace seul dans les deux.
- « elle ne compte pas » : les deux intervalles contiennent 0 et excluent 0,5.
- sinon « non tranche ».
Donne en plus : les deux grandeurs de Gaia, les deux de l'archive ; la temperature de l'etoile a la place de sa masse ; w et d50 trouves.

## Les autres resultats de 5 h 28 obtenus avec Gaia par moindres carres sont refaits sans les etoiles mal mesurees
Regle prise sur les etoiles seules : rayon, masse et temperature de Gaia et de l'archive en accord a moins de 4 fois leur dispersion habituelle
(ecart median retire ; dispersion robuste). Concernes : les constantes sans S, la comparaison aux relations publiees, les 1 140 formes, gp-elite sur les valeurs de Gaia.

## Resultat (7 h 09) : (1) 0,37 [0,12 ; 0,66], (2) 0,73 [0,36 ; 1,06] ; espace seul 0,46 [-0,83 ; 1,11] et 0,51 [-0,49 ; 1,34]. Selon la regle, « la masse de l'etoile compte ».
Controle de la methode, fait avant : 0,01 et 0,50 rendus pour 0 et 0,5 ; l'intervalle contient la verite 221 fois sur 240.
Mais la temperature de l'etoile, mise a la place de sa masse, explique bien plus : gain de 2 ln(vraisemblance) de 40, 57, 29 et 56 selon les sources, contre 9, 17, 7 et 58 pour la masse ;
exposant 1,7 a 2,0. S serait donc le reflet de la temperature de l'etoile. Deja publie : a flux egal, le rayon croit avec la temperature de l'etoile (Jin et al. 2025, arXiv:2501.06395).

## Ajout ecrit a 7 h 15, avant de regarder : la temperature de l'etoile
Notation : le gonflement est multiplie par (T_etoile / 5772 K)^s.
### T1. Replique independante : les 147 planetes de 0,1 a 0,36 masse de Jupiter. Jamais utilisees pour une grandeur de l'etoile autre que ses metaux.
Modele du second protocole pour les Saturnes, perte du sol dans le modele, sources croisees dans les deux sens (temperature d'etoile de l'archive avec rayon de Gaia, et l'inverse).
D'abord une simulation avec s = 1,8 pour savoir ce que cet echantillon peut voir.
« Confirme » : borne basse de s > 0 dans les deux sens. « Contredit » : les deux intervalles excluent 1,8 par le bas. Sinon « non tranche ».
### T2. Controles sur les 635 geantes. « L'effet tient » si la borne basse de s reste > 0 dans chacun :
(a) espace seul, dans les deux sens ; (b) autres courbes d'allumage, exp(-c/T^3) et 1-exp(-T^5/c), et une courbe libre (lineaire par morceaux) en T ;
(c) une erreur d'echelle sur le rayon des etoiles selon leur temperature : tout le rayon multiplie par (T_etoile)^k, k libre ; (d) la periode de l'orbite ajoutee au gonflement
(a chaleur recue egale, une etoile plus chaude tient ses planetes plus loin) ; (e) la masse de l'etoile ajoutee ; (f) les planetes trouvees jusqu'en 2018, puis depuis 2019.
### T3. Avec la temperature de l'etoile dans le modele, le test des metaux (d, e) est refait et donne a part, comme non prevu.

## Resultats (7 h 21)
T1 : cet echantillon ne peut rien dire. Une vraie valeur de 1,8 ressortirait a 1,6 +- 2,6 ou 1,7 +- 2,1 ; mesure : 4,7 [-1,1 ; 8,0] et 2,7 [-1,7 ; 7,9]. « Non tranche ».
T2 : la borne basse de s reste au-dessus de 0 dans chacun des controles (a) a (f), dans les deux sens. « L'effet tient ». Reference : 1,8 [1,1 ; 2,9] et 2,0 [1,5 ; 3,0] ; espace seul 3,2 [2,2 ; 4,6] et 3,4 [2,4 ; 5,8].
Avec la temperature de l'etoile dans le modele, sa masse et la periode de l'orbite n'apportent plus rien.
T3 : le retard d passe de 0,050 a 0,027 (tout Gaia), 0,029 et 0,051 (sources croisees) ; les intervalles contiennent toujours 0. Le verdict du second protocole ne change pas : « non tranche ».
Ajoutes ensuite, non prevus : l'age de l'etoile (l'exposant baisse a 1,1 [0,4 ; 2,4] et 1,5 [0,6 ; 2,6]), son rayon, les tranches de temperature, la lumiere sous 400 nm a la place de toute la chaleur.

---

# La lumiere bleue et ultraviolette. Regles ecrites le 30 decembre 2026 a 10 h 26, avant de regarder

## La question
A chaleur recue egale, les planetes des etoiles chaudes sont plus gonflees (troisieme feuille). Deux lectures :
- L (lumiere) : c'est la lumiere de courte longueur d'onde qui gonfle, et une etoile chaude en donne une plus grande part. Dans la formule, la chaleur recue est remplacee par la lumiere recue dans une couleur, sans constante de plus.
- A (ampleur) : la chaleur totale commande l'allumage, et le gonflement est multiplie par une puissance s de la temperature de l'etoile, une constante de plus.

## Deja vu, avec un corps noir a la place de la vraie lumiere (partie « light » de check.py)
Gains de 2 ln(vraisemblance), lumiere sous 400 nm contre ampleur : 54,8 contre 39,6 ; 52,8 contre 57,4 ; 46,8 contre 29,2 ; 49,1 contre 55,7 (635 planetes, quatre choix de sources).
Depuis l'espace seul : 26,3 contre 35,9 ; 17,4 contre 29,0 ; 24,3 contre 26,7 ; 14,6 contre 27,0. Donc un peu pour L sur l'ensemble, un peu pour A depuis l'espace, sans savoir ce que ces ecarts veulent dire.
Une etoile n'est pas un corps noir : ses metaux absorbent le bleu et l'ultraviolet.
Argument connu contre L : chez les planetes les plus chaudes, cette lumiere est arretee haut dans l'atmosphere et chauffe moins le fond (Lothringer & Barman 2019, arXiv:1903.12183).
Pas trouve de test publie de L ; Jin et al. 2025 disent seulement que la chaleur recue ne tient pas compte des spectres.

## La lumiere, mesuree
Magnitudes des etoiles : ultraviolet 0,23 micron (GALEX), U 0,36, B 0,44, V 0,55, R 0,65, I 0,80 (Gaia, tirees des spectres), J 1,24, H 1,65, K 2,16 (2MASS). Poussiere : A0 de Gaia.
Version 1, principale : la part de chaque couleur dans la lumiere totale est une fonction lisse de la temperature, des metaux et de la gravite de l'etoile, calee sur les magnitudes de toutes les etoiles de l'echantillon (aucun rayon de planete n'entre dans ce calage).
Version 2, controle : la lumiere mesuree de chaque etoile, corrigee de la poussiere, ramenee a la distance de la planete ; elle n'utilise ni la temperature ni le rayon de l'etoile.
Couleur principale : U. Raison : sous 400 nm, et mesuree pour la plupart des etoiles.

## D'abord, ce que les donnees peuvent dire
Planetes simulees avec L vraie, puis avec A vraie (memes planetes, meme dispersion, perte du sol), dans les deux choix croises de sources. Pour chacune, l'ecart E = gain de L moins gain de A.
Si les deux nuages de E se recouvrent trop (plus d'une simulation sur cinq du mauvais cote du point milieu), les donnees ne peuvent pas trancher, et je le dis avant de mesurer.

## Le test (635 geantes, modele de check.py, version 1, couleur U, deux choix croises de sources)
- « La lumiere l'emporte » : E mesure dans les 95 % centraux de L et hors de ceux de A, dans les deux choix.
- « L'ampleur l'emporte » : l'inverse, dans les deux choix.
- « Ni l'une ni l'autre » : E hors des 95 % centraux des deux, dans les deux choix.
- Sinon « non tranche ».

## Donne en plus
(a) les deux ensemble : w = part de la lumiere U dans l'allumage (0 : chaleur totale, 1 : lumiere U seule) et s = puissance de la temperature de l'etoile, avec leurs intervalles ;
(b) le gain couleur par couleur, de l'ultraviolet a l'infrarouge, sur les memes planetes ; (c) espace seul ; (d) version 2 ; (e) autres courbes d'allumage ;
(f) constantes ajustees sur les planetes connues fin 2018, jugees sur celles trouvees depuis ; (g) l'age de l'etoile ajoute ;
(h) les metaux : s'ils retirent de la lumiere U a leur etoile, L predit a elle seule un petit retard d ; combien, et que reste-t-il du retard quand L est dans le modele ?

## Resultat (10 h 40)
Ce que les donnees peuvent dire, avant de mesurer : beaucoup. E vaut 35 et 32 si L est vraie, -34 et -35 si A est vraie ; au plus une simulation sur cent du mauvais cote du milieu (quatre sur cent depuis l'espace).
Mesure, version 1, couleur U : E = +4,8 (rayon de Gaia, etoile de l'archive) et -16,4 (l'inverse).
Le premier est hors des 95 % centraux de L [9,5 ; 59,6] et de A [-58,7 ; -10,4] ; le second est hors de ceux de L [8,1 ; 53,4] et dans ceux de A [-55,3 ; -15,0].
Selon la regle : « non tranche ». Mais L seule tombe hors de ce qu'elle predit dans les deux choix, et aussi depuis l'espace (rangs de 1,5 % ; 0,5 % ; 0,5 % ; 0 %).

## Ajoute ensuite, non prevu
Les memes simulations avec les erreurs de mesure sur l'etoile : rien ne change. Les etoiles de 4800 a 6600 K seules : A est a sa place dans les quatre cas, L au bord ou dehors.
Un coude : au-dessus de 6600 K la temperature de l'etoile n'ajoute presque plus rien (35 planetes). gp-elite, a qui on donne la lumiere couleur par couleur.

## Defaut corrige a 11 h 15
Dans check.py, la probabilite moyenne de voir une planete du sol etait une somme sur 40 rayons possibles, trop grossiere pour les rayons rares : quelques planetes simulees recevaient une vraisemblance absurde.
La somme en a 52, resserres vers les rayons rares, et suit le calcul exact a 0,1 pres. Les gains bougent un peu (57,4 devient 54,9 ; 39,6 devient 39,8), aucune conclusion ne change.
Avec la nouvelle somme, E = +3,9 et -17,8.
