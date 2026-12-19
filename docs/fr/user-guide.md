# Guide d'utilisation de Kidux

*[English version](../en/user-guide.md) · [Versión en español](../es/user-guide.md)* · De la famille Kidux : [Kydux, apprendre Python avec la magie](https://kydux.kidux.org)

Ce guide s'adresse à l'adulte qui s'occupe d'un ordinateur Kidux. Les
enfants n'ont pas besoin de guide : chaque écran auquel ils ont accès
s'explique de lui-même.

## 1. Ce qu'il faut

- Un ordinateur avec un **processeur 64 bits**. Presque tous les PC de
  bureau et portables fabriqués depuis 2008 en ont un.
- Au moins **2 Go de mémoire vive**. 4 Go, c'est mieux.
- **32 Go de disque**, et le disque entier. Kidux garde le système sur une
  partie du disque et le travail des enfants sur une autre. Ainsi, le
  système peut être mis à jour, ou même réinstallé, sans toucher à rien de
  ce que les enfants ont fait.
- Un écran d'au moins **1280 sur 800** pixels, affiché à 100 %. Chaque
  écran de Kidux est fait pour tenir en entier à cette taille. Mieux vaut
  un écran qui a plus de place : **1920 sur 1080** à 100 %, ou un écran
  haute densité affiché plus grand, comme 2560 sur 1600 à 150 % ou les
  2880 sur 1800 d'un MacBook à 175 %, la taille que Kidux choisit de
  lui-même pour lui ; chacun laisse environ 1650 sur 1030 de place, ou
  plus. Les modules d'apprentissage qui ont des panneaux sur les côtés,
  comme Step, Kig et Scratch, et ceux qui ont un guide à côté, fonctionnent
  en 1280 sur 800 mais y sont à l'étroit ; avec cette place-là, ils sont
  confortables. Sur un écran plus petit que 1280 sur 800, comme 1366 sur
  768 ou 1024 sur 768, certains écrans de Kidux défilent, et certains
  modules d'apprentissage peuvent avoir des parties cachées ou mal
  fonctionner. La taille à laquelle tout est affiché se choisit dans
  l'espace adulte (section 8).

## 2. Installer Kidux

Il y a deux façons de mettre Kidux sur un ordinateur, et une troisième
possibilité pour le voir fonctionner avant même de lui confier un
ordinateur. Ce tableau résume laquelle convient à chaque cas :

| Ce que tu veux | Ce qu'il faut faire |
|---|---|
| **Installer Kidux sur un ordinateur** | **Télécharger l'installateur**, le copier sur une clé USB et démarrer l'ordinateur dessus. C'est la façon habituelle et la plus rapide, expliquée juste après, dans [Avec l'image de Kidux](#avec-limage-de-kidux). |
| **Essayer Kidux d'abord**, sur l'ordinateur que tu utilises tous les jours | Télécharger une image préparée pour un émulateur, sous Windows, macOS ou Linux, avec une famille déjà dedans. Rien n'est installé sur l'ordinateur lui-même. La page [Essayer Kidux dans un émulateur](try.md) explique comment faire. |
| **L'installer sur une Debian** que tu prépares toi-même | C'est expliqué plus bas, dans [Sur Debian](#sur-debian). Le résultat est exactement le même Kidux, mais cela prend environ une heure. |

### Avec l'image de Kidux

L'installateur de Kidux est l'image d'une clé USB : un seul fichier,
d'environ 750 Mo, avec tout ce dont Kidux a besoin. Tu le copies sur une
clé, tu démarres l'ordinateur dessus et, en quelques minutes, Kidux est
installé sur tout le disque de l'ordinateur. Il n'a besoin d'aucune
connexion réseau pendant l'installation.

Garde à l'esprit que tout ce qui se trouve sur le disque de l'ordinateur
est effacé. S'il y a quelque chose que tu veux garder, copie-le
ailleurs avant.

1. **Télécharge l'installateur.** Sur un autre ordinateur, télécharge le
   fichier [kidux-amd64.iso](https://iso.kidux.org/kidux-amd64.iso). Le nom
   complet du fichier indique la version de Kidux qu'il installe. Si tu
   veux vérifier que le téléchargement est arrivé entier, sa somme
   SHA-256 se trouve dans [SHA256SUMS](https://iso.kidux.org/SHA256SUMS),
   et la signature de cette liste, faite avec la clé de Kidux, dans
   [SHA256SUMS.sign](https://iso.kidux.org/SHA256SUMS.sign).

2. **Copie-le sur une clé USB** de 2 Go ou plus. Tu peux utiliser un
   programme comme [balenaEtcher](https://etcher.balena.io/) : choisis
   le fichier, choisis la clé et lance l'écriture. Tout ce qui se
   trouvait sur la clé est effacé. Une carte SD, ou tout autre support
   externe sur lequel l'ordinateur peut démarrer, fonctionne exactement de
   la même façon.

3. **Démarre l'ordinateur sur la clé.** Branche la clé, allume
   l'ordinateur et ouvre son menu de démarrage. En général, il faut pour
   cela appuyer sur F12, F11, F8, Échap ou F2 juste après l'avoir allumé ;
   sur un Mac, maintenir la touche Option enfoncée. Dans ce menu,
   choisis la clé. Si l'ordinateur a le **Secure Boot** activé, inutile
   de le désactiver : la clé démarre telle quelle.

4. **Choisis la langue.** Le menu de Kidux propose deux options :
   **Instalar Kidux**, en espagnol, et **Install Kidux**, en anglais.
   Choisis **Install Kidux** : l'installateur sera en anglais, mais
   c'est au premier démarrage que Kidux demande sa propre langue, et le
   français y est proposé. Si tu ne choisis rien, la première option
   démarre d'elle-même au bout de dix secondes. Si l'écran reste noir ou
   brouillé, redémarre l'ordinateur et choisis **Gráficos seguros /
   Safe graphics**, qui propose les deux mêmes options avec un affichage
   plus simple.

   ![Le menu de démarrage de Kidux, avec Install Kidux choisi](../images/fr/install-boot-menu.png)

5. **Réponds à l'installateur.** Ses étapes sont listées dans la colonne
   de gauche, et le bouton **Next** (Suivant) passe de l'une à l'autre.
   Voici ce que demande chaque étape :

   | Étape | Ce qu'elle demande |
   |---|---|
   | **Welcome** (Bienvenue) | Rien. Elle vérifie que l'ordinateur a assez de disque et de mémoire. |
   | **Location** (Emplacement) | Le fuseau horaire. Il se choisit sur la carte. |
   | **Keyboard** (Clavier) | La disposition du clavier, qu'on peut essayer dans la case en dessous. Ne t'inquiète pas si tu hésites : Kidux redemande sa propre langue et son clavier à son premier démarrage. |
   | **Partitions** | Rien à choisir. L'installateur efface tout le disque et le découpe comme Kidux en a besoin : le système sur une partie et le travail des enfants sur une autre. La page montre le disque avant et après. |
   | **Users** (Utilisateurs) | Un compte pour toi, l'adulte qui s'occupe de l'ordinateur. Elle demande ton nom, un nom d'utilisateur, le nom de l'ordinateur (`kidux` est déjà écrit) et un mot de passe, deux fois. Les enfants auront leurs propres comptes dans Kidux. Ce mot de passe n'est pas non plus celui qui ouvre l'espace adulte, qui se choisit au premier démarrage. Laisse **Log in automatically** (Se connecter automatiquement) décoché : Kidux démarre toujours sur son propre écran de connexion. |
   | **Summary** (Résumé) | Montre ce qui va se passer. Le bouton **Install** (Installer) lance l'installation, après une dernière question de confirmation. |
   | **Install** (Installation) | Une barre montre l'avancement. Cela prend quelques minutes. |
   | **Finish** (Fin) | Kidux est maintenant installé. Avec la case **Restart now** (Redémarrer maintenant) cochée, le bouton **Done** (Terminé) redémarre l'ordinateur. |

   La première page de l'installateur :

   ![La page d'accueil de l'installateur](../images/fr/install-welcome.png)

   Le disque, découpé comme Kidux en a besoin :

   ![La page Partitions, avec le disque avant et après](../images/fr/install-partitions.png)

   Ton compte, celui de l'adulte :

   ![La page Users, remplie](../images/fr/install-users.png)

   Ce qui va se passer :

   ![La page Summary](../images/fr/install-summary.png)

   Et la fin :

   ![La page Finish, avec Restart now coché](../images/fr/install-finished.png)

6. **Retire la clé** quand l'ordinateur redémarre. En démarrant, il
   affiche le logo de Kidux et commence son premier démarrage. La section
   suivante, *Le premier démarrage*, décrit ce qui se passe alors.

### Sur Debian

Kidux est construit sur [Debian](https://www.debian.org/), et il s'installe
par-dessus une Debian 13 sur laquelle il n'y a rien d'autre. L'ensemble
prend environ une heure, surtout de l'attente. Une partie se tape dans une
console texte, et chaque ligne que tu auras à taper est écrite ici.

Tout ce qui se trouve sur le disque de l'ordinateur est effacé. Copie
ailleurs avant tout ce que tu veux garder.

1. **Télécharge Debian.** Sur un autre ordinateur, va sur
   [debian.org/download](https://www.debian.org/download) et télécharge
   la petite image d'installation. C'est un fichier dont le nom ressemble à
   `debian-13.x.0-amd64-netinst.iso`.

2. **Copie-la sur une clé USB** de 1 Go ou plus, avec un programme comme
   [balenaEtcher](https://etcher.balena.io/) : choisis le fichier,
   choisis la clé et lance l'écriture. Tout ce qui se trouve sur la clé
   est effacé.

3. **Démarre l'ordinateur sur la clé.** Branche la clé. Si l'ordinateur a
   une prise pour un câble réseau, branches-en un aussi. Allume
   l'ordinateur et ouvre son menu de démarrage. En général, il faut
   appuyer sur F12, F11, F8, Échap ou F2 juste après l'avoir allumé, ou
   maintenir la touche Option enfoncée sur un Mac. Choisis la clé, puis
   **Graphical install**.

   ![Le premier menu de l'installateur de Debian](../images/en/install-debian-menu.png)

4. **Réponds à l'installateur.** Il pose une question à la fois, et
   **Continuer** passe à la suivante. La plupart des questions peuvent être
   laissées telles quelles. Voici celles qui comptent pour Kidux (les
   noms sont ceux de l'installateur de Debian en français) :

   | L'installateur demande | Réponse |
   |---|---|
   | Langue, pays, clavier | Les tiens. Kidux demande sa propre langue et son clavier à son premier démarrage. |
   | Réseau | Avec un câble, il ne demande rien. Sans câble, choisis ton Wi-Fi et tape son mot de passe. |
   | Nom de machine et domaine | N'importe quel nom, `kidux` par exemple. Laisse le domaine vide. |
   | Mot de passe du superutilisateur (root) | Laisse les deux cases **vides**. L'utilisateur créé ensuite pourra alors s'occuper de l'ordinateur. |
   | Nom complet, identifiant et mot de passe | Un compte pour toi, l'adulte. Les enfants auront les leurs dans Kidux. |
   | Partitionner les disques | **Assisté - utiliser un disque entier**, le disque de l'ordinateur, et **Partition /home séparée** : le système sur une partie du disque et le travail des enfants sur une autre. Puis **Terminer le partitionnement et appliquer les changements**, et **Oui** quand il demande s'il faut appliquer les changements ; **Non** est coché d'avance. |
   | Miroir de l'archive Debian, mandataire, enquête sur les paquets | Ce qui est choisi d'avance. |
   | Sélection des logiciels | Décoche **environnement de bureau Debian** et **GNOME**, et ne laisse cochés que les **utilitaires usuels du système**. Pas de bureau : Kidux apporte ses propres écrans. |
   | Programme de démarrage GRUB | La question n'est posée que sur un ordinateur ancien. **Oui**, sur le disque de l'ordinateur. |

   Le mot de passe du superutilisateur, laissé vide :

   ![L'écran du mot de passe du superutilisateur, avec les deux cases vides](../images/en/install-debian-root-password.png)

   Le schéma de partitionnement :

   ![Le schéma de partitionnement, avec « Partition /home séparée » choisi](../images/en/install-debian-partitions.png)

   Et les logiciels : les utilitaires usuels seuls.

   ![La sélection des logiciels, avec seulement « utilitaires usuels du système » coché](../images/en/install-debian-software.png)

   Quand l'installateur a terminé, retire la clé et laisse l'ordinateur
   redémarrer.

5. **Connecte-toi à Debian.** L'ordinateur démarre sur un écran texte qui
   demande un identifiant. Tape le nom d'utilisateur et le mot de passe
   donnés à l'installateur.

6. **Installe Kidux.** Tape ces lignes, une à la fois. Les trois
   premières récupèrent et installent l'adresse d'où viennent les paquets
   de Kidux, et la clé avec laquelle ils sont signés. Les deux dernières
   installent Kidux.

   ```
   wget https://apt.kidux.org/bootstrap/stable/kidux-archive-keyring.deb
   wget https://apt.kidux.org/bootstrap/stable/kidux-apt-source.deb
   sudo apt install ./kidux-archive-keyring.deb ./kidux-apt-source.deb
   sudo apt update
   sudo apt install kidux-base
   ```

   La première ligne qui commence par `sudo` demande ton mot de passe. La
   dernière montre ce qu'elle va installer et demande s'il faut continuer :
   appuie sur Entrée. Cela prend quelques minutes.

   ![Les deux premières lignes, tapées sur l'écran texte de Debian](../images/en/install-debian-console.png)

7. **Si l'ordinateur est en Wi-Fi, confie le Wi-Fi à Kidux.** Avec un
   câble réseau, saute cette étape.

   L'installateur de Debian a écrit le Wi-Fi auquel il s'est connecté dans
   un fichier à lui, `/etc/network/interfaces`. L'espace adulte de Kidux a
   une page **Réseau** pour se connecter à des réseaux Wi-Fi et en changer,
   mais elle ne peut pas changer un réseau écrit dans ce fichier. Retire-le
   donc du fichier maintenant.

   Ouvre le fichier :

   ```
   sudo nano /etc/network/interfaces
   ```

   Il ressemble à ceci. Le nom de ta carte Wi-Fi commence par `wl`, et
   le nom de ton réseau est sur la ligne qui commence par `wpa-ssid` :

   ```
   # This file describes the network interfaces available on your system
   # and how to activate them. For more information, see interfaces(5).

   source /etc/network/interfaces.d/*

   # The loopback network interface
   auto lo
   iface lo inet loopback

   # The primary network interface
   allow-hotplug wlp3s0
   iface wlp3s0 inet dhcp
           wpa-ssid MonReseau
           wpa-psk  son-mot-de-passe
   ```

   Supprime les lignes qui nomment la carte Wi-Fi : celles qui commencent
   par `allow-hotplug` et `iface`, et les lignes en dessous qui commencent
   par `wpa-`. Laisse le reste tel quel :

   ```
   # This file describes the network interfaces available on your system
   # and how to activate them. For more information, see interfaces(5).

   source /etc/network/interfaces.d/*

   # The loopback network interface
   auto lo
   iface lo inet loopback
   ```

   Enregistre avec Ctrl+O et Entrée, et quitte avec Ctrl+X.

8. **Redémarre.**

   ```
   sudo reboot
   ```

   L'ordinateur affiche le logo de Kidux et démarre pour la première fois.
   La section suivante décrit ce qui se passe alors. Maintenant que le
   Wi-Fi n'est plus dans le fichier, l'ordinateur n'est connecté à aucun
   réseau tant que tu ne te reconnectes pas depuis la page **Réseau** de
   l'espace adulte (section 8).

## 3. Le premier démarrage

À chaque démarrage, l'ordinateur affiche le logo de Kidux jusqu'à ce que
le premier écran soit prêt.

![Le logo de Kidux pendant le démarrage de l'ordinateur](../images/fr/boot-splash.png)

La première fois que l'ordinateur démarre, il se configure avec toi. Cela
prend quelques minutes. Tu n'as besoin d'aucun raccourci clavier ni
d'aucun terminal : il y a six écrans, l'un après l'autre.

1. **La langue.** Choisis la langue de l'ordinateur. Chaque langue est
   écrite dans ses propres mots, pour que tu trouves la tienne quelle que
   soit la langue de l'écran.

   ![Le choix de la langue](../images/fr/first-start-language.png)

2. **Le clavier.** Choisis le clavier de ton ordinateur. S'il n'est pas
   parmi les premiers, **Autre clavier…** liste tous les claviers qui
   existent, par leur nom dans la langue de l'ordinateur : taper les
   premières lettres d'un nom y mène. Un clavier qui existe en plusieurs
   versions les liste ensuite. Puis une ligne permet d'essayer le clavier :
   tape quelques lettres et, si elles sortent comme sur tes touches, appuie
   sur **Continuer**. L'écran redémarre de lui-même pour l'utiliser. À
   partir de là, chaque mot de passe se tape avec ce clavier, sur chaque
   écran qui en demande un, et chaque enfant tape aussi avec lui, sauf si
   tu lui en donnes un autre (section 8).

   ![Le choix du clavier](../images/fr/first-start-keyboard.png)

3. **Le mot de passe adulte.** Tape-le deux fois. Ce mot de passe ouvre
   l'espace adulte, où tu décides de tout ce qui concerne les enfants.
   Choisis-en un que les enfants ne devineront pas, et ne les laisse
   pas te voir le taper. Il n'y a aucune règle sur sa longueur ni sur ses
   caractères. Un mot de passe plus long est simplement plus difficile à
   deviner.

   ![Le choix du mot de passe adulte](../images/fr/first-start-adult-password.png)

4. **Les statistiques d'utilisation.** Quand l'ordinateur cherche des mises
   à jour, il indique au serveur de Kidux qu'il s'agit d'un ordinateur
   Kidux. Avec cet interrupteur activé, il y ajoute un identifiant créé
   pour cet ordinateur seul, afin que le projet le compte comme un
   ordinateur. Rien d'autre n'est envoyé : ni nom, ni version, rien qui
   concerne un enfant. Il est activé ; désactive-le si tu préfères,
   maintenant ou plus tard dans la page Système, rubrique Avancé. Appuie
   sur **Continuer**.

   ![Le partage des statistiques d'utilisation](../images/fr/first-start-statistics.png)

5. **Le premier enfant.** Tout ce qui concerne l'enfant tient sur un seul
   écran :

   - son prénom ;
   - une image à laquelle il se reconnaîtra ;
   - sa langue, et son clavier : **Celui de l'ordinateur** ;
   - son propre mot de passe, tapé deux fois. Pour un jeune enfant, il peut
     être très simple ;
   - la façon dont il peut utiliser l'ordinateur (section 6). Au départ,
     c'est une heure par jour.

   Un prénom et un mot de passe suffisent. Appuie sur **Ajouter**.

   ![Le premier enfant](../images/fr/first-start-child.png)

6. **C'est prêt.** L'écran de connexion apparaît, avec l'image de l'enfant.
   Tout peut être modifié plus tard depuis l'espace adulte, et d'autres
   enfants peuvent y être ajoutés.

   ![Tout est prêt](../images/fr/first-start-done.png)

## 4. L'écran de connexion

L'ordinateur démarre toujours ici. Il y revient aussi quand un enfant quitte
sa session.

![L'écran de connexion, avec l'image de chaque enfant](../images/fr/sign-in.png)

Chaque enfant a son image et son prénom. Pour entrer, un enfant touche son
image et tape son mot de passe. Dès qu'une image est touchée, l'écran passe
dans la langue de cet enfant. Deux enfants qui ont des langues différentes
voient chacun la sienne.

En bas de l'écran, en petits caractères, l'écran indique la version de
Kidux : **Kidux 0.2.3**, par exemple. Après une mise à jour, le numéro
change. L'écran de verrouillage l'indique aussi, sous le logo.

Sur un portable, le coin en haut à droite montre la batterie, le son,
l'éclairage du clavier et la luminosité de l'écran, comme sur l'écran d'un
enfant (section 5). Ce coin est présent sur cet écran, sur l'écran de
verrouillage et sur les écrans de l'adulte. Les touches propres au portable
pour ces réglages fonctionnent aussi sur tous ces écrans.

![La demande du mot de passe d'un enfant, en espagnol](../images/fr/password.png)

Un mauvais mot de passe n'est jamais une réprimande. L'écran dit que ce
n'est pas le bon mot de passe, et laisse l'enfant réessayer.

![Un mauvais mot de passe](../images/fr/wrong-password.png)

Si l'enfant a utilisé tout son temps de la journée, l'écran le dit et
propose **Demander plus de temps à un adulte**. Touche-le et tape le mot
de passe adulte. L'écran indique alors combien de temps il reste à
l'enfant, et propose quinze, trente ou soixante minutes, ou un nombre de
ton choix. Choisis-en un, et l'enfant entre.

![Un enfant qui a utilisé tout son temps](../images/fr/time-spent.png)

Un jour de la semaine qui n'est pas celui de l'enfant (section 6), l'écran
dit que l'ordinateur n'est pas pour lui aujourd'hui, et propose le même
**Demander plus de temps à un adulte**.

![Un jour qui n'est pas celui de l'enfant](../images/fr/day-off.png)

![Un adulte qui ajoute des minutes](../images/fr/adult-gives-time.png)

Deux autres boutons se trouvent dans les coins de l'écran :

- **Adulte**, en bas à gauche, demande le mot de passe adulte et ouvre
  l'espace adulte.
- **Éteindre**, en bas à droite, demande une fois, puis éteint ou
  redémarre l'ordinateur. Un enfant peut toujours le faire.

![Éteindre l'ordinateur ?](../images/fr/turn-off.png)

## 5. La session d'un enfant

### L'écran de l'enfant

Une fois entré, l'enfant voit son propre écran, et rien d'autre. On y
trouve :

- son image et son prénom ;
- l'horloge ;
- le temps qui lui reste aujourd'hui, quand son temps est limité. Il
  s'affiche sous forme de sablier avec les heures et les minutes,
  **00:51** par exemple. Poser le pointeur dessus, ou le toucher, dit la
  même chose en toutes lettres : *Il te reste 51 minutes* ;
- les modules d'apprentissage qu'un adulte a activés pour lui, une vignette
  chacun.

Sur un portable, le coin en haut à droite montre aussi ce que la machine
possède : la batterie et sa charge, le son, l'éclairage du clavier et la
luminosité de l'écran. Les trois derniers sont des boutons, et chacun ouvre
un curseur. Sous le curseur du son se trouve **Couper le son**. Un
ordinateur qui n'a pas l'une de ces choses ne l'affiche tout simplement pas.

Il arrive qu'un module ait quelque chose à dire à l'enfant. Messagerie, par
exemple, quand son serveur ne répond pas. Une bulle monte alors de la barre
en bas à droite, par-dessus ce qui est ouvert, et dit de quel module elle
vient. Elle disparaît d'elle-même au bout de quelques secondes. Une bulle
qui signale un problème peut rester jusqu'à ce que l'enfant la ferme avec
son **×**.

La cloche au bout à droite de la barre garde les dernières bulles, avec
l'heure de chacune, pour que l'enfant puisse en relire une qui est passée.
Un nombre à côté de la cloche indique combien il en est arrivé depuis la
dernière fois qu'elle a été ouverte, et **Effacer** vide la liste. Une
bulle ne fait jamais de bruit, et ne vient jamais d'un site web.

Un lien d'un module qui mène à Internet, comme la page d'aide d'un
programme, n'ouvre rien. À la place, une bulle dit *Ça ouvre Internet, qui
est fermé ici.*

![L'écran d'un enfant](../images/fr/launcher.png)

### Ouvrir un module

Chaque module activé pour l'enfant est une vignette, avec son image et son
nom dans la langue de l'enfant. L'enfant en ouvre un en le touchant. Cela
marche aussi au clavier : Tab jusqu'aux vignettes, les flèches jusqu'à
celle qu'il veut, et Entrée.

Quand il y a plus de vignettes que l'écran ne peut en contenir, une barre
apparaît à droite, et une ombre le long du bas montre qu'il y a d'autres
vignettes plus bas.

![Un module activé pour l'enfant](../images/fr/launcher-tile.png)

Un module s'ouvre en remplissant l'écran, au-dessus d'une barre qui reste
en bas. Plusieurs modules peuvent être ouverts en même temps, et l'enfant
passe de l'un à l'autre comme sur n'importe quel ordinateur. Toucher la
vignette d'un module déjà ouvert y conduit, plutôt que de l'ouvrir une
deuxième fois.

![Deux modules ouverts, et la barre](../images/fr/module-two-open.png)

### Un guide à côté d'un module

Certains modules sont accompagnés d'un guide : des leçons écrites pour
l'enfant, avec des étapes à suivre, ce qu'il faut observer, et des idées
pour aller plus loin. Le guide s'ouvre à droite quand le module s'ouvre, et
le module prend le reste de l'écran.

**Replier**, en haut du guide, le replie en une fine bande le long du bord,
pour laisser plus de place au module. Un clic sur la bande, ou sur
**Guide** dans la barre, le rouvre, à la leçon où en était l'enfant.

Pour un enfant qui a des fenêtres, le guide reste ouvert tant qu'un module
avec un guide est ouvert, et montre le guide du module en cours
d'utilisation. Le nom en haut du guide est une liste où choisir un autre
guide, et **Épingler** garde celui qui est choisi, quelle que soit la
fenêtre utilisée.

Une leçon peut avoir une *mission* : un fichier du module, à moitié fait,
avec ce qu'il faut essayer écrit à l'intérieur. La première fois que le
guide s'ouvre, les missions sont copiées dans les **Documents** de
l'enfant, dans un dossier qui porte le nom du module. La leçon explique
comment ouvrir sa mission depuis le menu **Fichier**, **Ouvrir** du module
lui-même.

Kig, Step et Kalzium ont un guide.

![Un guide à côté de Kig](../images/fr/module-kig-guide.png)

### La barre

La barre du bas contient toujours :

- **Accueil**, qui ramène l'écran de l'enfant ;
- un bouton pour chaque module ouvert, celui qui est à l'écran étant mis en
  évidence. Les boutons occupent toute la place entre **Accueil** et le
  temps restant.

Quand un module est à l'écran, la barre montre aussi le temps restant (le
sablier), **Fermer** et **Verrouiller**.

**Fermer** ferme le module à l'écran. On le demande d'abord au module,
comme à n'importe quel programme dont on ferme la fenêtre, pour qu'un
module qui a du travail non enregistré puisse le signaler. Si le module est
toujours ouvert dix secondes plus tard, la barre demande s'il faut le
fermer quand même :

- **Annuler** le laisse ouvert ;
- **Fermer quand même** le ferme. Ce qui n'était pas enregistré est perdu.

![Un module qui ne s'est pas fermé, et la barre qui pose la question](../images/fr/launcher-close-question.png)

### Le clavier

Quelques touches font ce que font les boutons de la barre :

- La **touche Windows** (celle avec le logo ; **⌘** sur un clavier de Mac),
  pressée seule, ramène à l'accueil.
- **Alt+Tab** passe d'un module ouvert à l'autre, dans l'ordre de la barre.
  Elle va au suivant, à droite du module à l'écran, et du dernier revient
  au premier. Depuis l'écran de l'enfant, elle va au premier. Tant que
  **Alt** est maintenue, chaque appui sur **Tab** éclaire le module suivant
  dans la barre, et relâcher **Alt** conduit à celui qui est éclairé.
  **Alt+Maj+Tab** fait le tour dans l'autre sens. Alt+Tab ne va jamais à
  l'écran de l'enfant : c'est le rôle de la touche Windows. Avec un seul
  module ouvert, et à l'écran, elle ne fait rien.
- **Alt+F4** correspond à **Fermer**. Pressée à nouveau pendant que la
  barre pose sa question, elle ferme le module quand même.

Poser le pointeur sur un bouton de la barre montre la touche qui fait la
même chose, pour que l'enfant apprenne les touches. Sur un Mac, où F4
demande la touche fn, **Fermer** indique **Alt+(fn)F4**. Le module auquel
Alt+Tab conduirait indique **Alt+Tab**.

### Les touches propres à un portable et son capot

Les touches d'un portable pour la luminosité de l'écran, l'éclairage du
clavier et le son (plus fort, moins fort et couper le son) font ce qu'elles
indiquent, dans n'importe quel module. Le coin de l'écran de l'enfant
montre aussitôt le nouveau niveau.

Fermer le capot verrouille la session de l'enfant et éteint l'écran et
l'éclairage du clavier ; puis l'ordinateur se met en veille, comme
l'indique la page **Mise en veille** de l'espace adulte (section 8). Ouvrir
le capot le réveille et rallume l'écran, avec l'éclairage tel qu'il était,
sur l'écran de verrouillage, où l'enfant tape son mot de passe pour
continuer. Le temps ne compte pas tant que le capot est fermé.

Les mêmes touches fonctionnent sur l'écran de connexion et sur l'écran de
verrouillage, et y fermer le capot éteint aussi l'écran et l'éclairage du
clavier.

### Les fichiers, verrouiller et quitter

Un fichier que l'enfant crée dans un module est gardé dans ses propres
dossiers, où n'importe quel autre module peut l'ouvrir.

![L'accueil, avec un module encore ouvert dans la barre](../images/fr/launcher-with-module-open.png)

Trois boutons se trouvent en bas de l'écran de l'enfant :

- **Verrouiller**, en bas à gauche, verrouille l'écran tout de suite. C'est
  ainsi qu'un enfant s'absente sans dépenser de temps : le temps ne compte
  pas tant que l'écran est verrouillé, et tout reste exactement comme
  c'était.
- **Quitter** termine la session et ramène l'écran de connexion. Il demande
  d'abord si le travail de l'enfant est enregistré, car quitter ferme tous
  les modules.
- **Éteindre** fait apparaître l'écran de verrouillage, d'où l'ordinateur
  peut être éteint.

Une session laissée sans activité se verrouille aussi d'elle-même. Après
cinq minutes sans que personne ne touche au clavier ou à la souris, l'écran
se verrouille, comme le ferait un économiseur d'écran. Un module qui joue
tout seul ne fait pas exception. Après dix minutes, l'écran s'éteint, et
l'éclairage du clavier avec lui. Cela se passe sur chaque écran de
l'ordinateur, y compris les écrans de connexion et de verrouillage, et le
premier contact les rallume. Un adulte peut changer ces deux durées dans la
page **Système** de l'espace adulte (section 8).

Verrouiller l'écran laisse chaque module exactement où il en était.
Quitter, depuis l'écran de l'enfant ou depuis l'écran de verrouillage,
ferme tous les modules avec la session : mieux vaut donc enregistrer
d'abord.

![Quitter demande d'abord](../images/fr/log-out.png)

Une clé USB ou la carte d'un appareil photo branchée sur l'ordinateur est
prête en quelques secondes, quel que soit celui qui l'utilise. Une bulle
indique son nom à l'enfant. Ses fichiers se trouvent dans les fenêtres
**Ouvrir** et **Enregistrer** de chaque module, sous le nom de la clé, pour
chaque enfant : une partie sauvegardée sur un autre ordinateur s'ouvre de
là, et un dessin enregistré là repart à la maison sur la clé. Dans Kig,
Kalzium et Step, elle se trouve sous **media**, puis le nom de la clé. Il
n'y a rien à appuyer avant de la retirer : une fois que le module a fini
d'enregistrer, la clé peut simplement être débranchée. Malgré tout, tant
qu'une clé est branchée, un bouton avec une clé dessus se trouve dans la
barre, à côté de la cloche. Il liste les clés, et **Retirer** à côté de
l'une d'elles la prépare à partir, comme sur n'importe quel ordinateur :
une bulle dit quand on peut la débrancher. Si un module a encore un de ses
fichiers ouvert, la bulle le dit et la clé reste : ferme le fichier dans
le module et réessaie. Le bouton d'éjection à côté d'une clé dans les
fenêtres **Ouvrir** et **Enregistrer** d'un module fait la même chose. Une
clé retirée est de nouveau prête une fois rebranchée. Rien de ce qui se
trouve sur une clé ne s'exécute comme un programme sur l'ordinateur.

![Une clé branchée : la bulle qui le dit](../images/fr/drive-connected.png)

![La fenêtre Enregistrer d'un module, avec les clés dans son panneau latéral](../images/fr/drive-save-window.png)

![Retirer une clé depuis la barre](../images/fr/drive-take-out.png)

### Quand le temps est sur le point de finir

Dix, cinq et une minute avant la fin du temps de l'enfant, une bulle de
Kidux monte de la barre et lui dit d'enregistrer son travail. Elle reste
jusqu'à ce que l'enfant la ferme, et la suivante prend sa place. Quand le
temps est écoulé, l'écran de verrouillage apparaît de lui-même.

![Le temps est écoulé](../images/fr/time-is-up.png)

## 6. Le temps

Chaque enfant utilise l'ordinateur de l'une de trois façons. Un adulte
choisit laquelle :

- **Quand il veut.** Il n'y a pas de limite. L'ordinateur compte quand même
  le temps passé par l'enfant, pour qu'un adulte puisse le voir.
- **Un temps fixe chaque jour.** Tant de minutes par jour. Le temps compte
  tant que la session est déverrouillée, que l'enfant fasse quelque chose
  ou non, et il s'arrête quand l'écran est verrouillé. La journée
  recommence à quatre heures du matin, pas à minuit, pour qu'une session du
  soir ne soit pas coupée en deux. Le temps supplémentaire qu'un adulte
  donne ce jour-là dure jusqu'à la fin de la journée.
- **Seulement quand un adulte le permet.** L'enfant ne peut pas entrer tant
  qu'un adulte ne lui a pas donné de temps, sur l'écran de connexion. Le
  temps donné ainsi est gardé jusqu'à ce qu'il soit utilisé, même d'un jour
  à l'autre.

Les deux premières façons s'appliquent les **jours** de la semaine qu'un
adulte coche. Pour un nouvel enfant, tous les jours sont cochés. Les autres
jours, l'ordinateur n'est pas pour l'enfant : il ne peut pas entrer à moins
qu'un adulte lui donne du temps, et ce temps dure jusqu'à la fin de la
journée. Un enfant qui utilise encore l'ordinateur quand un tel jour
commence, à quatre heures du matin, trouve l'écran verrouillé, comme
lorsque son temps est écoulé.

Deux choses sont bonnes à savoir :

- Le temps compte tant que la session est déverrouillée. Une session
  laissée ouverte pendant le dîner consomme le temps de la journée.
  L'enfant devrait verrouiller l'écran chaque fois qu'il s'absente.
- Le temps déjà utilisé est conservé après un redémarrage, une coupure de
  courant ou un plantage.

## 7. L'écran de verrouillage

L'écran de verrouillage apparaît par-dessus la session d'un enfant quand
son temps est écoulé, quand l'enfant verrouille l'écran, quand la session
reste sans activité quelques minutes, quand le capot d'un portable est
fermé, et chaque fois que quelqu'un appuie sur le bouton d'alimentation de
l'ordinateur. Ce que faisait l'enfant reste exactement comme c'était,
en dessous, et plus rien de ce qui lui appartient ne tourne.

![L'écran de verrouillage](../images/fr/lock-screen.png)

L'écran de verrouillage propose quatre choses :

- **Continuer.** L'enfant tape son propre mot de passe et reprend, tant
  qu'il lui reste du temps.
- **Adulte.** Tape le mot de passe adulte, puis choisis l'une de quatre
  choses :
  - **donner plus de temps**, avec sous les yeux le temps qu'il reste à
    l'enfant ;
  - **déverrouiller pour enregistrer le travail**, qui déverrouille l'écran
    quelques minutes sans les compter, pour que l'enfant puisse enregistrer
    et verrouiller à nouveau ;
  - **quitter**, qui termine la session ;
  - l'**espace adulte** (section 8).
- **Quitter.** L'enfant tape son propre mot de passe et la session se
  termine.
- **Éteindre.** Il demande une fois, puis éteint l'ordinateur.

![Ce qu'un adulte peut faire sur l'écran de verrouillage](../images/fr/lock-adult-options.png)

Le bouton d'alimentation n'éteint jamais l'ordinateur de lui-même. Il fait
toujours apparaître cet écran. Ainsi, un mot de passe n'est jamais tapé que
sur un écran qui appartient vraiment à Kidux, et jamais sur quelque chose
qu'un programme de l'enfant aurait dessiné pour lui ressembler.

## 8. L'espace adulte

### L'ouvrir et le fermer

Appuie sur **Adulte** sur l'écran de connexion, ou sur **Adulte** puis
**Espace adulte** sur l'écran de verrouillage, et tape le mot de passe
adulte. L'espace adulte couvre tout l'écran. Il se ferme avec **Fermer**,
avec la touche Échap, ou de lui-même après cinq minutes sans contact (ou
après les minutes réglées dans la page **Système** pour un ordinateur
laissé sans activité). Personne ne peut le laisser ouvert par erreur.

Une habitude garde le mot de passe adulte pour toi seul : **appuie sur le
bouton d'alimentation de l'ordinateur avant de le taper**, chaque fois
qu'un enfant a utilisé l'ordinateur. Le bouton d'alimentation fait toujours
apparaître l'écran de verrouillage, qui appartient à Kidux. L'écran sur
lequel tu tapes ensuite n'est donc jamais quelque chose qu'un programme
de l'enfant a dessiné.

L'espace adulte a cinq pages : **Enfants**, **Modules**, **Fichiers**,
**Système** et **Réseau**. Chaque page tient sur un écran, et tout se
modifie sur place, sans passer d'un écran à l'autre.

Quand une page contient plus que ce que l'écran peut afficher, avec
beaucoup d'enfants ou de modules, ou sur un petit écran, une barre apparaît
à sa droite ou le long de son bas, et une ombre apparaît sur le bord où la
page continue. Fais glisser la barre, ou fais défiler, pour voir la
suite. Tous les écrans de Kidux font de même.

### Enfants

En haut de la page se trouvent tous les enfants, celui qui est choisi étant
mis en évidence, et **Ajouter un enfant**.

En dessous se trouve le temps de l'enfant choisi :

- le temps qu'il a utilisé aujourd'hui ;
- des boutons pour **donner plus de temps** tout de suite ;
- **Reste aujourd'hui** : le nombre de minutes qu'il lui reste. Tu peux
  le changer pour n'importe quel nombre, zéro compris, et appuyer sur
  **Définir**. Le mettre à zéro termine son temps maintenant, même s'il est
  en train d'utiliser l'ordinateur : l'écran de verrouillage apparaît
  aussitôt.

En dessous se trouve tout ce qui concerne l'enfant :

- son prénom ;
- son image ;
- sa langue et, à côté, son **clavier**. C'est **Celui de
  l'ordinateur** : l'enfant tape avec le clavier de l'ordinateur, quelle
  que soit sa langue. Pour un enfant qui doit taper avec un autre, choisis
  **Autre clavier…** et prends-le dans la liste ; il est le sien dès sa
  prochaine entrée, et **Celui de l'ordinateur** lui redonne celui de
  l'ordinateur. L'écran de connexion, l'écran de verrouillage et cet
  espace utilisent toujours le clavier de l'ordinateur, si bien qu'un mot
  de passe se tape toujours sur les mêmes touches ;
- un nouveau mot de passe, si tu veux le changer ;
- la façon dont il peut utiliser l'ordinateur (section 6), et les **jours**
  de la semaine où elle s'applique, du lundi au dimanche ;
- **Fenêtres**, expliqué plus bas.

Modifie ce que tu veux et appuie sur **Enregistrer**. Ce qui ne peut
pas être enregistré est signalé à son emplacement, et le reste est
enregistré. **Ajouter un enfant** montre la même page, vide.

**Supprimer** demande une fois, sur la même page. Supprimer un enfant
efface son compte et tout ce qu'il contient. **Supprimer, mais garder ses
fichiers** efface le compte mais laisse les fichiers de l'enfant sur
l'ordinateur. Un enfant qui a une session ouverte ne peut pas être
supprimé tant qu'il ne l'a pas quittée.

![Un enfant, dans l'espace adulte](../images/fr/panel-children.png)

![L'image d'un enfant, changée et enregistrée](../images/fr/panel-child.png)

### Fenêtres

**Fenêtres** est désactivé pour un nouvel enfant. Chaque module
d'apprentissage remplit alors l'écran au-dessus de la barre, ce qui est le
plus simple pour un jeune enfant.

Avec **Fenêtres** activé, les modules de l'enfant s'ouvrent dans des
fenêtres, plusieurs à la fois, comme sur n'importe quel ordinateur :

- chaque fenêtre a une barre de titre pour la déplacer, des bords pour la
  redimensionner, et des boutons pour la réduire, l'agrandir et la fermer ;
- ce qui est copié dans une fenêtre peut être collé dans une autre ;
- la barre a un bouton pour chaque fenêtre. Celle qui est utilisée est mise
  en évidence, et une fenêtre réduite est plus pâle. Toucher un bouton fait
  passer sa fenêtre au premier plan. Quand il y a plus de boutons que de
  place, une flèche à chaque bout fait apparaître les autres ;
- **Accueil**, et la touche Windows, montrent le bureau : toutes les
  fenêtres réduites et les vignettes de l'enfant visibles. Toucher une
  vignette, ou le bouton d'une fenêtre dans la barre, ramène les fenêtres
  comme elles étaient, avec celle demandée devant. Une fenêtre que l'enfant
  a réduite reste réduite.

Le changement s'applique la prochaine fois que l'enfant entre.

Certains modules d'apprentissage, un vrai navigateur web par exemple, ne
fonctionnent qu'avec des fenêtres. Ils l'indiquent dans la page
**Modules**, où ils ne peuvent pas être activés pour un enfant sans
fenêtres.

![Deux fenêtres à la fois, pour un enfant qui a des fenêtres](../images/fr/windows-desk.png)

### Modules

La page **Modules** liste chaque module d'apprentissage installé sur
l'ordinateur, avec son nom et ce à quoi il sert. À côté du nom, en plus
petits caractères, figurent les âges auxquels le module est destiné et sa
version. En dessous, quand il y en a, **Modules recommandés avant :**
nomme les modules qu'il vaut mieux faire d'abord. C'est un conseil :
n'importe quel module peut être activé pour n'importe quel enfant.

Les deux listes sont classées par âge recommandé, des modules pour les plus
jeunes à ceux pour les plus grands. La case de recherche **Trouver un
module**, en haut, filtre les listes pour ne montrer que les modules dont
le nom ou la description correspond à ce que tu tapes.

Chaque module a un interrupteur pour chaque enfant, sous l'image de
l'enfant. Un interrupteur est enregistré dès que tu le bascules, et
l'écran de l'enfant suit aussitôt, même s'il est en train d'utiliser
l'ordinateur.

![Un module activé pour un enfant](../images/fr/panel-modules.png)

Sous les modules installés, **Ajouter des modules** liste les modules
d'apprentissage proposés par Kidux qui ne sont pas encore sur l'ordinateur,
avec les mêmes âges et les modules à faire d'abord.

- **Installer** en ajoute un. Le module monte aussitôt parmi les modules
  installés, avec une barre qui montre où en est l'installation, à
  l'endroit où seront ses interrupteurs. Quand c'est fait, le module est
  désactivé pour chaque enfant, et un message en bas de la page le dit. La
  page reste à ta disposition pendant ce temps : tu peux la faire défiler, et
  installer ou supprimer d'autres modules. Ils attendent leur tour, chaque
  ligne indiquant *En attente…*, et passent l'un après l'autre.
- **Réglages** apparaît sur la ligne d'un module qui a des réglages. Il
  ouvre ce qu'un adulte peut régler dans ce module pour chaque enfant : une
  colonne par enfant, et chaque réglage avec ce qu'il fait écrit en
  dessous. Une modification est enregistrée dès qu'elle est faite. Le
  réglage de BASIC est *Tape-le pour moi* : désactivé, l'enfant tape
  lui-même chaque programme du guide.
- **Supprimer**, au bout de la ligne d'un module installé, demande une
  fois, sur cette ligne, et retire le module de l'ordinateur, avec les
  programmes qui n'avaient été installés que pour lui. Ce que chaque enfant
  a créé avec reste dans ses propres dossiers. Ce que le module gardait
  pour chaque enfant, comme sa progression et ses réglages, reste aussi, et
  le module le retrouve s'il est réinstallé.
- **Chercher des modules** demande à Kidux ce qu'il propose maintenant. Il
  faut une connexion à Internet.

Les modules ne s'installent et ne se suppriment que lorsqu'aucun enfant n'a
de session ouverte, pour que rien de ce qu'un enfant utilise ne change sous
ses yeux.

![Des modules d'apprentissage à ajouter](../images/fr/panel-modules-available.png)

### Fichiers

La page **Fichiers** sert aux fichiers de chaque enfant et aux clés USB et
cartes branchées : copier une partie sauvegardée, un dessin ou un projet
d'une clé vers un enfant, d'un enfant vers une clé ou d'un enfant à un
autre, et supprimer ce qui ne sert plus. Elle liste les clés branchées en
ce moment, chacune avec **Retirer**, qui la prépare à être débranchée,
comme le fait le bouton de la barre d'un enfant. **Ouvrir les fichiers**
ouvre un gestionnaire de fichiers par-dessus l'espace adulte, avec le
dossier de chaque enfant à son nom, dans **Enfants**, et les clés, sous
**Clés USB et cartes**. Un fichier copié dans le dossier d'un enfant
appartient à cet enfant, comme s'il l'avait créé. Ferme sa fenêtre pour
revenir à la page.

Ce qui est supprimé là ne peut pas être récupéré : il n'y a pas de
corbeille. Le gestionnaire de fichiers se ferme avec l'espace adulte, de
lui-même après les mêmes minutes sans contact, ou avec le bouton
d'alimentation de l'ordinateur. Il ne montre rien de l'ordinateur à part
les dossiers des enfants et les clés.

![La page Fichiers](../images/fr/panel-files.png)

![Les dossiers des enfants et une clé](../images/fr/adult-files.png)

### Système

La page **Système** contient, de haut en bas :

- **La version de Kidux**, et en dessous, en plus petit, la version de
  chacune de ses parties. C'est ce qu'il faut donner à quiconque t'aide
  à trouver ce qui ne va pas. À côté de la version se trouvent les mises à
  jour (section 10).
- **Le mot de passe de secours.** Il permet de démarrer l'ordinateur
  autrement depuis le menu de démarrage, si Kidux ne démarre plus
  (section 11). Note-le en lieu sûr.
- **Le changement du mot de passe adulte**, en tapant l'actuel puis le
  nouveau deux fois.
- **La langue et le clavier de l'ordinateur.** Changer la langue ne
  change aucun clavier. Pour changer le clavier, choisis-le dans la liste,
  ou **Autre clavier…** pour tous les autres. Une page permet de
  l'essayer : tape quelques lettres, puis le mot de passe adulte, sur le
  nouveau clavier, et appuie sur **Enregistrer**. Un mot de passe qui ne
  sort pas juste garde le clavier tel qu'il était : tu ne te retrouves
  jamais avec un mot de passe que tu ne peux pas taper.
- **La taille de tout ce qui est à l'écran.** Elle est sur
  **Automatique** tant que tu ne choisis pas, et la taille qui en
  résulte est indiquée entre parenthèses : **Automatique (175 %\*)**, par
  exemple. Automatique veut dire aussi grand que l'écran le permet en
  gardant de la place. Choisis une taille plus petite pour avoir plus
  de place sur un grand écran, ou plus grande pour tout agrandir.

  Les tailles marquées d'un \* ne sont pas des multiples entiers de 100 %.
  Un module d'apprentissage fait pour X11, l'ancien système d'affichage de
  Linux, peut paraître flou à l'une d'elles. Si c'est le cas, choisis
  une taille sans \*.

  Une taille plus grande laisse moins de place. À 200 %, un écran de 1280
  sur 800 a la place d'un écran de 640 sur 400. Kidux est fait pour la
  place d'un 1280 sur 800. Avec moins, certains de ses écrans défilent, et
  certains modules d'apprentissage peuvent mal s'afficher.
- **Sans activité** : après combien de minutes sans contact la session
  d'un enfant se verrouille d'elle-même (cinq, au départ), et après combien
  n'importe quel écran de l'ordinateur s'éteint (dix). Le premier nombre
  est aussi la durée pendant laquelle cet espace reste ouvert. Change l'un
  ou l'autre nombre, puis appuie sur **Définir**. L'espace adulte prend
  les nouveaux nombres aussitôt ; la session d'un enfant les prend la
  prochaine fois que l'enfant entre.

La langue et la taille sont enregistrées dès que tu les choisis, et le
clavier une fois le mot de passe adulte tapé avec lui :

- sur l'écran de connexion, ils s'appliquent quand tu fermes l'espace
  adulte. L'écran redémarre avec eux, ce qui prend un instant ;
- sur l'écran de verrouillage, ils s'appliquent au prochain démarrage d'un
  écran, puisque l'écran de verrouillage ne peut pas redémarrer par-dessus
  la session d'un enfant ;
- l'écran d'un enfant les prend la prochaine fois que l'enfant entre.

![Le système, dans l'espace adulte](../images/fr/panel-system.png)

### Avancé

**Avancé**, à la fin de la page Système, concerne la façon dont le
pointeur de cet ordinateur se déplace, et les cas où quelque chose ne
fonctionne pas sur cet ordinateur en particulier.

**Vitesse du pointeur** et **Défilement à deux doigts** ont chacun cinq
crans, de *Beaucoup plus lent* à *Beaucoup plus rapide*, et sont
enregistrés dès qu'un cran est choisi. Ils s'appliquent à la session d'un
enfant à partir de sa prochaine connexion. L'écran de connexion, l'écran
de verrouillage et cet espace gardent les réglages propres à l'ordinateur.
Deux doigts sur un pavé tactile font défiler la page. En *Normal*, ils la
font défiler deux fois moins loin que la plupart des ordinateurs, ce qui
convient aux petits mouvements d'un enfant, et *Beaucoup plus rapide*
correspond à la plupart des ordinateurs. Essaie un cran avec les doigts
de l'enfant avant de le garder.

**Options de Chromium** sert pour un module d'apprentissage fait de pages
web, ou pour ScratchJr, qui contient Chromium, quand il s'affiche mal sur
l'écran de cet ordinateur : avec des taches de bruit ou des restes
d'anciennes images, ou avec une image qui ne change que lorsque le pointeur
bouge. Une option écrite dans la case, une par ligne, change la façon dont
Chromium dessine. Elle prend effet la prochaine fois que le module est
ouvert.

Sous la case, la page liste les options qui valent la peine d'être
essayées, dans l'ordre où les essayer, chacune avec ce qu'elle fait. Tu
peux sélectionner leurs lettres et les copier dans la case. Laisse la
case vide, sauf si tu sais de quelle option ton ordinateur a besoin :
vide, c'est ce que Kidux fait de lui-même.

![Avancé : le pointeur et les options de Chromium](../images/fr/panel-system-advanced.png)

**Console texte**, à la fin de la page, sert aux réparations par quelqu'un
qui connaît Linux. **Ouvrir** affiche une connexion en mode texte sur un
écran à part et ferme l'espace adulte. Elle demande le nom d'utilisateur et
le mot de passe de l'administrateur, le compte créé à l'installation de
Kidux, et non le mot de passe adulte. Tape `exit` pour revenir. Une
connexion à laquelle personne ne répond disparaît au bout de deux minutes,
et le bouton d'alimentation de l'ordinateur ramène toujours l'écran de
connexion.

### Mise en veille

**Mise en veille**, à côté d'**Avancé** à la fin de la page Système,
concerne ce que fait l'ordinateur quand son capot se ferme, et quand
personne ne l'utilise pendant un moment. En veille, il consomme un peu de
batterie, et revient aussitôt, là où il en était, quand le capot s'ouvre ou
qu'une touche est pressée. Kidux ne se met jamais en hibernation,
c'est-à-dire qu'il n'enregistre jamais sa mémoire sur le disque pour
s'éteindre : sur certains ordinateurs, le démarrage suivant ne parvient pas
à restaurer ce qui a été enregistré, et l'ordinateur ne démarre plus.

**À la fermeture du capot** peut être **Mettre en veille**, ce que fait
Kidux tant que tu ne choisis pas, ou **Rien** : le capot ne fait que
verrouiller la session et éteindre l'écran. C'est pareil sur batterie et
sur secteur. Si un autre écran est branché, fermer le capot éteint
seulement l'écran du portable, et l'ordinateur reste allumé. Le choix
s'applique dès qu'il est fait.

**En cas d'inactivité** est ce qui se passe quand personne ne touche
l'ordinateur pendant quelques minutes, vingt au départ : **Mettre en
veille**, ou **Éteindre seulement l'écran**. Choisis l'un des deux et
les minutes, puis appuie sur **Définir**. Les écrans de connexion et de
verrouillage le prennent à leur prochain démarrage, la session d'un enfant
à la prochaine connexion de l'enfant. L'écran peut s'éteindre plus tôt :
c'est la ligne **Sans activité** de la page Système. Rien ne se passe
pendant qu'une vidéo est lue ou qu'un programme demande à l'ordinateur de
rester allumé. Chaque écran compte ses propres minutes : la session d'un
enfant laissée sans activité se verrouille d'abord, et l'écran de
verrouillage compte alors depuis le début.

Avant que l'ordinateur se mette en veille, pour quelque raison que ce soit,
la session d'un enfant se verrouille, pour que le temps d'un enfant ne soit
jamais consommé pendant que l'ordinateur dort. Sur un ordinateur qui ne
peut pas se mettre en veille, la page le signale par un avertissement, et
fermer le capot ou le laisser inactif ne fait que le verrouiller et
éteindre l'écran.

![Mise en veille : le capot, et l'action en cas d'inactivité](../images/fr/panel-system-power.png)

### Réseau

La page **Réseau** montre comment cet ordinateur est connecté :

- **Connexion** : chaque connexion sur une ligne, Wi-Fi ou câble, avec le
  nom du réseau, son signal et l'adresse de l'ordinateur, ou **Non
  connecté**.
- **Routeur** : si le routeur, la box par laquelle passe la connexion,
  répond.
- **Chercher à nouveau** interroge à nouveau le routeur et recherche les
  réseaux Wi-Fi. La page le fait d'elle-même quand elle s'ouvre.

Quand le Wi-Fi de l'ordinateur peut être modifié d'ici, les réseaux Wi-Fi à
portée sont listés en dessous, celui qui est utilisé en premier. Chacun
indique son signal, et un cadenas s'il a un mot de passe.

- **Se connecter** rejoint un réseau. Quand le réseau demande un mot de
  passe, la page le demande sur la même ligne. L'ordinateur garde le mot de
  passe, et se reconnecte ensuite au réseau de lui-même, avant même que
  quelqu'un entre.
- **Oublier** fait que l'ordinateur ne se connecte plus de lui-même à un
  réseau. Il demande d'abord.

Changer de réseau peut laisser les modules des enfants sans connexion
pendant un moment.

La page peut se connecter au réseau d'une maison ou d'un café, avec ou sans
mot de passe. Un réseau de bureau ou d'école qui demande son propre nom
d'utilisateur ne peut pas être configuré ici.

![La page Réseau](../images/fr/panel-network.png)

### Un Wi-Fi configuré à l'installation de Debian

Si la page Réseau indique que le Wi-Fi a été configuré à l'installation de
Debian, elle montre la connexion mais ne peut pas la modifier, car
l'installateur de Debian a configuré le Wi-Fi à sa façon. Pour le modifier
depuis la page, confie-le à Kidux une fois pour toutes. Fais-le devant
l'ordinateur lui-même, pas depuis un autre ordinateur connecté à lui par ce
Wi-Fi.

1. Ouvre une console texte. La section 11 explique comment.

2. Ouvre le fichier de l'installateur :

   ```
   sudo nano /etc/network/interfaces
   ```

3. Trouve les lignes qui commencent par `allow-hotplug` ou `iface` et qui
   nomment la carte Wi-Fi. Son nom commence par `wl`. Supprime ces lignes,
   et les lignes en dessous qui commencent par `wpa-`. Enregistre le
   fichier.

4. Redémarre l'ordinateur :

   ```
   sudo reboot
   ```

La façon dont l'installateur faisait fonctionner le Wi-Fi s'arrête avec le
redémarrage. À partir de là, c'est Kidux qui fait fonctionner la carte
Wi-Fi. Quand l'écran de connexion est revenu, ouvre l'espace adulte, va
dans **Réseau**, et connecte-toi au Wi-Fi depuis la page avec son mot de
passe. Dès lors, la page peut le modifier.

## 9. Modules d'apprentissage

Chaque module d'apprentissage est quelque chose qu'un enfant peut ouvrir
depuis son écran. Un adulte active chaque module pour chaque enfant, dans
la page **Modules** de l'espace adulte (section 8).

L'un d'eux est propre à Kidux : **Kydux**, un jeu pour apprendre Python,
fait par les mêmes mains. Il se joue sur son site web, si bien que tout le
monde peut aussi y jouer sans Kidux, dans n'importe quel navigateur web,
sur [kydux.kidux.org](https://kydux.kidux.org).

Certains modules sont faits de pages web. Ils s'ouvrent en plein écran
au-dessus de la barre, dans le navigateur web Chromium, sans barre
d'adresse ni onglets, et ne montrent jamais que leurs propres pages. Un
lien qui en sort vers ailleurs ne mène nulle part. Les mots de Chromium
lui-même, sur la page qu'il affiche à la place d'une page bloquée ou dans
ses menus, sont dans la langue de l'enfant. Chromium est un gros programme,
d'environ 300 Mo, et il arrive avec le premier module de ce genre.

Quelques modules sont une porte vers un seul site sur Internet. Ils
montrent ce site et rien d'autre d'Internet. Un lien vers tout autre site
ne mène nulle part, et Chromium affiche une page qui dit qu'il est bloqué.
Leurs noms et descriptions disent quel site ils ouvrent et ce qu'il
demande, comme un compte ou un abonnement, pour qu'un adulte le sache avant
d'en activer un. Ils ont besoin d'Internet chaque fois qu'ils sont
utilisés. Ce qu'un tel site mesure de ses visites, et ce qu'il demande au
sujet des cookies, relève du site lui-même.

Les modules dont le nom commence par **[Test]** sont là pour vérifier que
Kidux fonctionne, pas pour qu'un enfant les utilise. Un module qui indique
**Un dossier, pas un paquet** a été copié à la main sur l'ordinateur plutôt
qu'installé ; **Supprimer** retire son dossier.

### Kydux

**Kydux** est un jeu pour apprendre à programmer en Python, pour les
enfants à partir de huit ans. Un jeune sorcier ou une jeune sorcière arrive
dans une école de magie, et chaque pas s'y fait en écrivant un peu de
Python. Il a une histoire amusante qui garde l'intérêt des enfants, et des
leçons courtes qui expliquent les idées fondamentales de la programmation.
Chaque niveau se résout avec un petit programme que l'enfant doit écrire
avec ce que les leçons lui ont appris, de plus en plus difficile, et avec
de l'aide pour ne pas rester bloqué.

Kydux fait partie de la famille Kidux, et nous l'avons fait comme
[alternative à CodeCombat](https://kydux.kidux.org). Il a besoin
d'Internet, parce que c'est un jeu qui se joue sur le web. On peut aussi y
jouer depuis n'importe quel ordinateur, sur
[kydux.kidux.org](https://kydux.kidux.org).

Les parties de chaque enfant sont gardées sur l'ordinateur, dans le
stockage propre au navigateur, et sont toujours là après l'avoir fermé ou
redémarré. Elles peuvent être exportées, pour en garder une copie ou pour
les emmener sur un autre ordinateur.

![Kydux](../images/fr/module-kydux.png)

Pour en savoir plus : [la page de Kydux](modules/kydux.md).

### GCompris

**GCompris**, c'est plus d'une centaine d'activités pour les enfants de
deux à dix ans : lire et écrire, compter, les couleurs et les formes, et
apprendre à se servir du clavier et de la souris, chacune sous forme d'un
petit jeu. Il parle la langue de l'enfant.

Ses voix et certaines de ses images ne sont pas sur l'ordinateur au départ.
GCompris les récupère de lui-même sur Internet les premières fois qu'il est
utilisé ; il lui faut donc une connexion à ce moment-là. Il fonctionne sans
elles tant qu'elles ne sont pas arrivées. L'espace adulte le signale avant
l'installation de GCompris.

GCompris occupe tout l'écran au-dessus de la barre. Le bouton **Accueil**
de la barre ramène l'enfant à ses autres activités.

![GCompris](../images/fr/module-gcompris.png)

Pour en savoir plus : [la page de GCompris](modules/gcompris.md).

### Tux Typing

**Tux Typing** apprend à un enfant à taper au clavier. Des lettres et des
mots tombent du ciel, et l'enfant attrape chacun en le tapant, un niveau
plus difficile à chaque fois. Ses menus sont dans la langue de l'enfant, et
les mots qui tombent aussi : un enfant francophone attrape des mots
français. Il est destiné aux enfants de six à douze ans. GCompris, qui
apprend d'abord les lettres du clavier, est un bon début avant lui. Son
menu **Leçons** contient le cours de dactylographie de Kidux : en
français, quinze leçons pour le clavier AZERTY, qui apprennent à taper
avec les dix doigts, une rangée à la fois, et dont les trois dernières
apportent les lettres accentuées. Dans chaque exercice, le clavier dessiné ne porte que les
touches qu'on est en train de travailler.

Tux Typing garde ses scores et ses réglages pour lui, pas dans les dossiers
de l'enfant. Supprimer le module les conserve pour son retour.

![Tux Typing](../images/fr/module-tuxtype.png)

Pour en savoir plus : [la page de Tux Typing](modules/tuxtype.md).

### ScratchJr

**ScratchJr**, c'est Scratch pour les plus petits, de cinq à sept ans. Des
personnages bougent, parlent et jouent quand l'enfant assemble des blocs
illustrés, sans un mot à lire. C'est l'application du MIT elle-même, telle
que sa communauté l'a portée sur ordinateur, et elle apporte sa propre
copie d'un moteur de navigateur web : environ 380 Mo.

Les projets de l'enfant sont gardés dans un dossier de ses **Documents**,
**ScratchJR**, que ScratchJr crée la première fois qu'il est ouvert.
Supprimer le module les y laisse.

![ScratchJr](../images/fr/module-scratchjr.png)

Pour en savoir plus : [la page de ScratchJr](modules/scratchjr.md).

### Jeux Blockly

**Jeux Blockly**, ce sont des énigmes qui apprennent les idées de la
programmation avec des blocs, un cran plus difficile à chaque fois :
guider un personnage dans un labyrinthe, faire voler un oiseau, dessiner
avec une tortue, faire un film et faire de la musique. Elles sont destinées
aux enfants de six à douze ans qui lisent un peu. Elles sont dans la langue
de l'enfant, et fonctionnent sans Internet. Les jeux se souviennent de
l'endroit où l'enfant en est arrivé, et supprimer le module le conserve
pour son retour.

![Jeux Blockly](../images/fr/module-blockly-games.png)

Pour en savoir plus : [la page des Jeux Blockly](modules/blockly-games.md).

### Scratch

**Scratch** est l'éditeur que les enfants utilisent à l'école pour faire
des jeux, des histoires et des animations en assemblant des blocs. C'est
l'éditeur de Scratch lui-même, dans la langue de l'enfant, sans la
communauté du site de Scratch : rien de ce que fait un enfant n'est
partagé, et personne d'autre ne peut le voir. Il est destiné aux enfants à
partir de huit ans. ScratchJr, pour les plus jeunes, est un bon début avant
lui.

Sa bibliothèque de personnages, d'arrière-plans et de sons vient des
serveurs de la Scratch Foundation quand un enfant l'ouvre ; il lui faut donc
Internet à ce moment-là. Tout le reste fonctionne sans. Les vidéos des
tutoriels ne se lisent pas : elles sont sur un site web, et un module ne
montre que ses propres pages.

Pour garder un projet, l'enfant choisit **Fichier**, puis **Sauvegarder
sur votre ordinateur**. Une fenêtre des dossiers de l'enfant s'ouvre, dans
**Téléchargements**, pour choisir où garder le projet et sous quel nom, et
**Enregistrer** le garde. **Fichier**, puis **Load from your computer**
(Scratch laisse cette entrée en anglais), ouvre la même fenêtre pour y
choisir un projet. Un projet
enregistré depuis Scratch s'ouvre aussi dans TurboWarp, et inversement.

![Scratch](../images/fr/module-scratch.png)

Pour en savoir plus : [la page de Scratch](modules/scratch.md).

### TurboWarp

**TurboWarp**, c'est Scratch en plus rapide : le même éditeur, les mêmes
blocs et les mêmes fichiers de projet, avec un compilateur qui fait tourner
les projets bien plus vite. Choisis-le à la place de Scratch sur un
ordinateur lent, ou quand Scratch ne tourne pas bien sur celui-ci. Ce qui
est dit plus haut de Scratch vaut aussi pour TurboWarp : sa bibliothèque
vient d'Internet, et un projet est gardé dans les dossiers de l'enfant,
choisi dans une fenêtre, et rouvert depuis eux. Un projet ne s'ouvre qu'à
partir d'un fichier. TurboWarp ne peut pas en récupérer un sur le site de
Scratch par son numéro.

![TurboWarp](../images/fr/module-turbowarp.png)

Pour en savoir plus : [la page de TurboWarp](modules/turbowarp.md).

### BASIC

**BASIC** est le langage que parlaient les premiers ordinateurs familiaux,
et c'est toujours une bonne façon de commencer à écrire des programmes. Le
module est un petit ordinateur de cette époque à gauche, et un guide pour
s'en servir à droite. Il est destiné aux enfants de huit à quatorze ans qui
lisent bien, dans la langue de l'enfant, et il n'a besoin de rien sur
Internet.

La moitié gauche a trois parties : l'éditeur en haut, où l'enfant écrit le
programme ; une rangée de boutons ; et l'écran en dessous, où le programme
montre ce qu'il fait. **Lancer** lance le programme, tout comme
Ctrl+Entrée. Un programme qui ne se termine jamais s'arrête avec
**Arrêter**, ou avec Échap. Quand une ligne contient une erreur, le texte
sous l'écran dit quelle ligne, et l'éditeur la signale.

La moitié droite est le guide, un chapitre à la fois, avec **Précédent**,
**Suivant** et la liste des **Chapitres**. L'enfant y lit un programme et
le tape dans l'éditeur. Le bouton sous chaque programme le tape à sa place,
sauf si un adulte a désactivé *Tape-le pour moi* pour l'enfant dans les
**Réglages** de BASIC de l'espace adulte, pour que l'enfant tape lui-même
chaque programme. Les trente chapitres vont d'un premier `PRINT` au dessin,
à la couleur, au son et à des jeux à garder. Chaque chapitre se termine par
des idées pour continuer à essayer, et un encadré **Pour l'adulte** qui dit
ce que le chapitre enseigne.

Le programme de l'éditeur y reste quand BASIC est fermé, jusqu'à ce que
l'enfant appuie sur **Nouveau**. Pour garder un programme, **Enregistrer**
ouvre une fenêtre des dossiers de l'enfant, dans **Téléchargements**, pour
choisir où le garder et sous quel nom, sous forme de fichier `.bas`.
**Ouvrir** ouvre la même fenêtre pour en rouvrir un.

![BASIC](../images/fr/module-basic.png)

Pour en savoir plus : [la page de BASIC](modules/basic.md).

### Wikipédia

**Wikipédia** est une porte vers l'encyclopédie entière, dans la langue de
l'enfant, et vers les projets vers lesquels elle renvoie, comme le
Wiktionnaire et Wikilivres. C'est Wikipédia telle que tout le monde la lit,
écrite pour tout le monde et pas seulement pour les enfants ; c'est donc un
adulte qui décide si un enfant la lit, à partir de huit ans. Un lien qui
sort de Wikipédia et de ses projets ne mène nulle part.

Une barre en haut de la fenêtre a **Précédent** et **Suivant**, qui vont à
la page d'avant et à la page d'après. Ils sont grisés quand il n'y a nulle
part où aller. **Alt+Gauche**, et le bouton « précédent » d'une souris qui
en a un, reviennent aussi en arrière. Wikipédia a besoin d'Internet chaque
fois qu'elle est utilisée.

![Wikipédia](../images/fr/module-wikipedia.png)

Pour en savoir plus : [la page de Wikipédia](modules/wikipedia.md).

### Messagerie

**Messagerie** est une boîte aux lettres à l'enfant, dans Thunderbird, le
programme de messagerie, pour les enfants à partir de huit ans. L'enfant y
lit et y écrit ses messages, et n'a rien à configurer : le compte est celui
qu'un adulte lui donne. Elle fonctionne avec Gmail, Outlook, iCloud et tout
autre fournisseur qui parle IMAP. Il lui faut Internet pour envoyer et
recevoir.

Un adulte indique le compte dans les **Réglages** de Messagerie de l'espace
adulte : l'**Adresse e-mail** de l'enfant, et le **Nom** sous lequel
partent ses messages. Messagerie trouve d'elle-même les serveurs du
fournisseur pour Gmail, Outlook, Hotmail, iCloud, Yahoo et la plupart des
autres. Pour un fournisseur qu'elle ne trouve pas, **Serveur entrant** et
**Serveur sortant** prennent les serveurs IMAP et SMTP du fournisseur, tels
qu'il les donne, par exemple `imap.example.org`. Un serveur sur un port
particulier s'écrit avec le port, par exemple `imap.example.org:143`.

L'adulte ouvre ensuite Messagerie avec l'enfant la première fois. Pour un
compte Gmail ou Outlook, la fenêtre de connexion de Google ou de Microsoft
s'ouvre dans Messagerie. L'adulte s'y connecte, avec la seconde étape si le
compte en a une, et Messagerie reste connectée. Pour tout autre
fournisseur, Messagerie demande le mot de passe une fois. L'adulte le tape,
avec la case pour le retenir cochée, et Messagerie le garde. Le mot de
passe reste dans la partie de l'ordinateur propre à l'enfant, que personne
d'autre sur l'ordinateur ne peut lire. L'espace adulte ne l'a jamais.

Le compte Google d'un enfant de moins de treize ans est supervisé avec
Family Link, et Google ne laisse pas un tel compte se connecter à
Messagerie. Pour lui, c'est le module **Gmail** qu'il faut.

Ce que l'enfant change dans le compte est remis en place la prochaine fois
que Messagerie s'ouvre, et un compte ajouté à la main disparaît : le compte
est toujours celui indiqué dans l'espace adulte. Sans adresse dans l'espace
adulte, ou avec un fournisseur que Messagerie ne trouve pas et aucun
serveur indiqué, Messagerie s'ouvre avec seulement ses dossiers locaux.

Un lien dans un message ne mène nulle part. Une pièce jointe est
enregistrée dans les **Téléchargements** de l'enfant, et jamais ouverte
avec un autre programme. Le tchat de Messagerie, ses modules
complémentaires et ses réglages avancés sont fermés. Quand un serveur ne
répond pas, Messagerie le dit dans une bulle au-dessus de la barre, et dans
la ligne en bas de sa fenêtre.

![Messagerie](../images/fr/module-mail.png)

Pour en savoir plus : [la page de Messagerie](modules/mail.md).

### Gmail

**Gmail** est une porte vers le site de Gmail, pour un enfant qui a un
compte Google, à partir de huit ans. C'est Gmail tel qu'il est sur
n'importe quel ordinateur, dans la langue de l'enfant, et le module
l'ouvre, lui et aucun autre site : un lien qui en sort ne mène nulle part.
C'est le module pour un enfant de moins de treize ans, dont le compte
Google est supervisé avec Family Link et ne peut pas se connecter à
**Messagerie**. Il convient à n'importe quel compte Google, pour une famille
qui préfère le site. Kidux n'a aucun lien avec Google. Il a besoin
d'Internet chaque fois qu'il est utilisé.

Un adulte indique le compte Google de l'enfant dans les **Réglages** de
Gmail de l'espace adulte, comme **Adresse e-mail**. La page de connexion de
Google s'ouvre alors avec l'adresse déjà écrite. L'adulte ouvre Gmail avec
l'enfant la première fois et s'y connecte, avec le mot de passe et, si
Google la demande, la seconde étape. Gmail reste connecté ensuite. Le
fermer, quitter la session ou éteindre l'ordinateur ne déconnecte pas
l'enfant, et Google ne redemande que quand il le décide. Le mot de passe
n'est tapé que dans la page de Google ; l'espace adulte ne l'a jamais. Le
site peut poser une question sur ses cookies la première fois ; c'est la
question de Google lui-même.

![Gmail](../images/fr/module-gmail.png)

Pour en savoir plus : [la page de Gmail](modules/gmail.md).

### Kig

**Kig**, c'est de la géométrie qu'un enfant peut faire bouger. Des points,
des droites, des cercles et des figures se placent sur le plan, et chacun
garde sa règle quand l'enfant déplace ce à partir de quoi il a été
construit : le milieu reste au milieu, et la parallèle reste parallèle. Il
est destiné aux enfants de dix à quatorze ans, dans la langue de l'enfant,
et il fonctionne sans Internet. Ce qu'un enfant dessine peut être enregistré
dans un fichier de ses dossiers. Il est accompagné d'un guide de six
leçons.

![Kig](../images/fr/module-kig.png)

Pour en savoir plus : [la page de Kig](modules/kig.md).

### Kalzium

**Kalzium**, c'est le tableau périodique. Chaque élément s'ouvre sur ce à
quoi il ressemble, l'endroit où il a été découvert, une photo et un dessin
de son atome. Un curseur montre quels éléments sont solides, liquides ou
gazeux à n'importe quelle température, et il y a un glossaire des mots. Il
est destiné aux enfants à partir de dix ans, dans la langue de l'enfant, et
il fonctionne sans Internet. Il est accompagné d'un guide de trois leçons.

![Kalzium](../images/fr/module-kalzium.png)

Pour en savoir plus : [la page de Kalzium](modules/kalzium.md).

### Step

**Step** est un terrain de jeu de physique. L'enfant place des corps, des
ressorts, des cordes et des forces sur le plan, lance la simulation et
regarde ce qui se passe, avec des instruments de mesure et des graphiques
pour le lire. Les exemples de son menu Fichier sont des expériences prêtes à
lancer. Il est destiné aux enfants à partir de dix ans, dans la langue de
l'enfant, et il fonctionne sans Internet. Son menu pour télécharger
d'autres expériences est désactivé. Une expérience peut être enregistrée
dans un fichier des dossiers de l'enfant. Il est accompagné d'un guide de
six leçons.

![Step](../images/fr/module-step.png)

Pour en savoir plus : [la page de Step](modules/step.md).

### Simulations

**Simulations**, ce sont des expériences avec lesquelles jouer à l'écran :
construire un nombre, équilibrer une balançoire, courber un rayon de
lumière, frotter un ballon sur un pull, construire un atome, mettre des
planètes en orbite. Ce sont les simulations interactives de PhET, créées
par l'Université du Colorado à Boulder et utilisées dans les écoles du
monde entier. Kidux les a choisies pour les enfants de six à quatorze ans
et les a classées par groupe et par âge, dans la langue de l'enfant. Elles
sont sur l'ordinateur et fonctionnent sans Internet. Chacune s'ouvre dans
son propre cadre, avec **Simulations** en haut pour revenir à la liste. Les
simulations sont les versions que PhET a publiées sous la licence Creative
Commons Attribution 4.0. Kidux n'a aucun lien avec PhET.

![Simulations](../images/fr/module-simulations.png)

![Une simulation ouverte](../images/fr/module-simulations-open.png)

Pour en savoir plus : [la page de Simulations](modules/simulations.md).

### Photographie

**Photographie** est un guide pour prendre des photos avec un vrai appareil
photo, pour les enfants de huit à douze ans qui lisent bien, dans la langue
de l'enfant. Il n'a besoin de rien sur Internet, mais il lui faut un
appareil : n'importe quel appareil avec une molette ou un menu pour ses
modes, qu'il soit compact, bridge ou reflex, et pour commencer, même un
téléphone. L'exemple du guide est l'Olympus XZ-2. L'encadré **Sur
l'appareil Olympus XZ-2** de chaque chapitre dit quel bouton, quelle
molette ou quel menu fait ce que le chapitre enseigne, et que les autres
appareils ont la même chose sous d'autres noms.

Les trente chapitres commencent par une boîte noire percée d'un trou, ce
qu'est toujours tout appareil photo. Ils continuent avec l'objectif,
l'obturateur, l'ouverture et la sensibilité ISO ; les modes de l'appareil,
et pourquoi le mode manuel est le plus fiable sous une lumière stable ; la
façon dont l'appareil mesure la lumière et l'endroit où il fait la mise au
point ; la profondeur de champ, la photo de près et le zoom. Viennent
ensuite la composition, la lumière, la couleur et les personnes. Les
derniers chapitres parlent de regarder les photos et de les choisir. Chaque
chapitre a des photos de son effet, des dessins de ce que montre l'écran de
l'appareil, un **Essaie** à faire avec l'appareil le jour même, et des
idées pour continuer à essayer. Un encadré **Pour l'adulte** dit ce que le
chapitre enseigne et ce pour quoi aider : une pièce sombre, une lampe de
poche, le flash, une rue au crépuscule.

**Précédent**, **Suivant** et la liste des **Chapitres** permettent de se
déplacer dans le guide. La plupart des photos sont des photos libres
d'autres personnes, chacune créditée en dessous. Quand aucune ne montrait
clairement un effet, une image créée par un ordinateur le montre, et le dit
en dessous.

![Photographie](../images/fr/module-photography.png)

Pour en savoir plus : [la page de Photographie](modules/photography.md).

### CodeCombat

**CodeCombat** est une porte vers le site de CodeCombat, où les enfants à
partir de neuf ans apprennent à écrire du vrai Python et du vrai JavaScript
en jouant : un héros parcourt chaque niveau comme le lui dit le programme
de l'enfant. Le site appartient à CodeCombat, il est dans la langue de
l'enfant, et le module l'ouvre, lui et aucun autre site. Kidux n'a aucun
lien avec CodeCombat.

Il a besoin d'Internet, et d'un compte CodeCombat. Les premiers niveaux
sont gratuits. La plus grande partie du site demande un abonnement, qu'un
adulte achète sur un autre ordinateur, puisque le module n'ouvre aucun
autre site.

Un adulte indique le compte de chaque enfant dans les **Réglages** de
CodeCombat de l'espace adulte : son adresse e-mail et son mot de passe. Le
module connecte alors l'enfant de lui-même chaque fois qu'il est ouvert, en
affichant *Connexion à CodeCombat…* pendant ce temps. Il met la langue du
site dans celle de l'enfant et ouvre l'endroit où le jeu commence. L'enfant
ne voit jamais le mot de passe. Quand le compte est faux ou que le site ne
répond pas, le module le dit et propose de réessayer.

Si aucun compte n'est indiqué, le module dit que le plus simple est qu'un
adulte le renseigne dans l'espace adulte, et propose en attendant un bouton
pour se connecter à la main. Ce bouton ouvre la fenêtre de connexion du
site, où l'enfant tape l'adresse e-mail et le mot de passe du compte. Se
connecter avec Google, Facebook ou Clever ne mène nulle part ici.

![CodeCombat](../images/fr/module-codecombat.png)

Pour en savoir plus : [la page de CodeCombat](modules/codecombat.md).

### Expedition Code

**Expedition Code** est une porte vers le site d'Expedition Code, un jeu de
programmation pour les enfants à partir de neuf ans qui ont déjà un peu
programmé : les missions s'accomplissent en écrivant du code dans le style
de JavaScript, seul ou avec jusqu'à deux autres joueurs dans une salle. Le
site appartient à son auteur, il est en anglais uniquement et en version
bêta, et le module l'ouvre, lui et aucun autre site. Kidux n'a aucun lien
avec Expedition Code.

Il a besoin d'Internet, et d'aucun compte : l'enfant choisit un nom et un
avatar, et le site lui donne une phrase secrète à noter, qui lui permet de
revenir depuis un autre ordinateur. La vidéo par laquelle le site commence
est sur YouTube, qui reste fermé ici.

![Expedition Code](../images/fr/module-expedition-code.png)

Pour en savoir plus : [la page d'Expedition
Code](modules/expedition-code.md).

## 10. Mises à jour et réinstallation

Les mises à jour s'installent d'elles-mêmes, chaque matin et en
arrière-plan. Elles comprennent les mises à jour de sécurité de Debian et
celles de Kidux, et il n'y a rien à faire pour les recevoir. Tant qu'un
enfant est dans sa session, les mises à jour attendent, et elles
s'installent une fois que le dernier enfant a quitté la sienne, pour que
rien de ce qu'utilise un enfant ne change entre-temps. Si un enfant essaie
d'entrer pendant qu'elles s'installent, l'écran lui dit que l'ordinateur se
met à jour, et il peut entrer un moment plus tard.

Les mises à jour de Kidux viennent de `apt.kidux.org`, un serveur du
projet. Comme tout serveur web, il enregistre chaque requête avec l'adresse
d'où elle vient, et ces enregistrements indiquent au projet combien
d'ordinateurs font tourner Kidux et quels modules ils installent. La
requête dit qu'elle vient d'un ordinateur Kidux et rien de plus : ni nom, ni
version, rien qui concerne un enfant. **Partager les statistiques
d'utilisation**, dans la page Système, rubrique Avancé, ajoute un
identifiant créé pour cet ordinateur seul, afin qu'il soit compté comme un
ordinateur plutôt que comme une adresse ; il est activé tant que tu ne le
désactives pas.

Si tu veux les installer tout de suite, sans attendre le lendemain
matin, utilise la page **Système** de l'espace adulte :

1. Appuie sur **Chercher des mises à jour**. La page indique combien il y
   a de mises à jour, et lesquelles.
2. Appuie sur **Installer**. Une barre montre où en est l'installation.
3. Si une mise à jour demande de redémarrer l'ordinateur, la page le dit,
   avec **Redémarrer maintenant**.

Les mises à jour ne s'installent que lorsqu'aucun enfant n'a de session
ouverte, pour que rien de ce qu'utilise un enfant ne change sous ses yeux.
La page le signale si un enfant a une session ouverte.

![Des mises à jour trouvées, dans l'espace adulte](../images/fr/panel-updates-found.png)

![Les mises à jour installées](../images/fr/panel-updates-done.png)

L'ordinateur ne s'éteint pas et ne redémarre pas au milieu d'une mise à
jour. Si on le lui demande pendant qu'une mise à jour s'installe, depuis
l'écran de connexion, l'écran de verrouillage ou **Redémarrer maintenant**,
il dit qu'il termine une mise à jour et qu'il s'éteindra, ou redémarrera,
tout seul quand ce sera fini, et propose **Annuler**. Laisse-le branché
pendant ce temps. Le bouton d'alimentation de l'ordinateur, maintenu
enfoncé quelques secondes, l'éteint quand même, comme sur n'importe quel
ordinateur ; et une mise à jour interrompue, par ce bouton, une coupure de
courant ou une batterie vide, est terminée par l'ordinateur lui-même au
démarrage suivant, avant qu'aucun enfant ne puisse se connecter.

![L'extinction attend une mise à jour](../images/fr/power-held.png)

## 11. En cas de problème

### Kidux ne démarre pas

Après une mise à jour, l'ordinateur peut démarrer comme il démarrait avant
elle, sans mot de passe :

1. Allume l'ordinateur, et appuie une fois sur Échap pendant la première
   seconde, avant que le logo n'apparaisse. Un menu s'affiche.
2. Choisis la deuxième ligne, **Kidux (the version before)**, avec les
   flèches du clavier, et appuie sur Entrée.

Si l'écran demande un nom d'utilisateur au lieu d'afficher le menu, c'est
qu'Échap a été pressée une fois de trop : éteins l'ordinateur,
rallume-le, et appuie dessus une seule fois.

L'ordinateur garde aussi la façon de démarrer propre à Debian, derrière le
mot de passe de secours, celui qu'affiche la page **Système** de l'espace
adulte.

1. Ouvre le menu comme ci-dessus.
2. Choisis la première entrée Debian. Le menu demande un nom
   d'utilisateur et un mot de passe. Le nom d'utilisateur est `kidux`. Le
   mot de passe est le mot de passe de secours.

L'ordinateur démarre comme une Debian ordinaire, sans les écrans de Kidux.
Quelqu'un qui connaît Debian peut alors chercher ce qui ne va pas.

### Un administrateur a besoin d'une connexion en mode texte

Kidux désactive les connexions en mode texte, car une invite de connexion
sur l'ordinateur d'un enfant est une porte d'entrée. L'espace adulte en
ouvre une pour l'administrateur : dans la page **Système**, **Avancé**,
puis **Console texte** et **Ouvrir** (section 8). Elle demande le nom et le
mot de passe propres à l'administrateur.

Sur un ordinateur dont l'espace adulte est inaccessible, retrouves-en une
depuis le menu de démarrage, le temps d'une réparation :

1. Ouvre le menu comme ci-dessus.
2. Appuie sur `e` sur l'entrée **Kidux**.
3. Ajoute `kidux.console` à la fin de la ligne qui commence par `linux`.
4. Appuie sur F10.

Les connexions en mode texte reviennent pour ce démarrage seulement.

### L'ordinateur ne se met pas en veille

Un administrateur avec une connexion en mode texte (ci-dessus), ou par SSH,
peut voir ce que l'ordinateur sait faire et ce qu'il a fait :

```sh
busctl call org.freedesktop.login1 /org/freedesktop/login1 \
    org.freedesktop.login1.Manager CanSuspend
systemd-inhibit --list                # ce qui le maintient allumé
journalctl -b | grep -i suspend
```

`yes` ou `challenge` à la première commande veut dire qu'il peut se mettre
en veille. Le journal dit pourquoi il ne l'a pas fait pour le capot :
`sudo journalctl -t kidux-daemon | grep -i lid`. Kidux met l'ordinateur en
veille quand il voit le capot se fermer, et pas quand un autre écran est
branché ou que le capot est déjà rouvert.

### Retirer Kidux d'un ordinateur

Supprime le paquet `kidux-session` et redémarre. L'ordinateur redevient
une machine Debian ordinaire. Les comptes des enfants, leurs fichiers et
chaque réglage restent, si bien que Kidux peut être remis plus tard
exactement comme il était.

## 12. Obtenir de l'aide

Ouvre une demande (« issue ») sur la page GitHub du projet, en anglais ou
en espagnol.
