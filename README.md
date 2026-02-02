Puissance 4 Android
===================

Ce dossier contient une version Kivy du Puissance 4 et un spec Buildozer pour générer un .apk.

Fichiers importants:
- main.py : l'application Kivy (interface + IA)
- buildozer.spec : configuration pour Buildozer

Générer l'.apk (Linux) :

1) Installer Buildozer (Linux) et dépendances (voir docs Buildozer)

```bash
sudo apt update
sudo apt install -y buildozer python3-pip python3-venv git
python3 -m pip install --user -U buildozer
```

2) Depuis ce dossier, initialiser puis build:

```bash
cd "Puissance 4 android"
# (optionnel) buildozer init  # si vous voulez régénérer le spec
buildozer android debug
```

Le .apk généré se trouvera dans `bin/` (par ex. `bin/puissance4-0.1-debug.apk`).

Remarques:
- L'application utilise Kivy (Tkinter n'est pas supporté sur Android), j'ai porté la logique IA dans `main.py`.
- Sur mobile, le mode `impossible` peut être lent selon le CPU; réglez la difficulté en changeant le spinner.