# 📚 Interface Bibliothèque — Flask + MySQL

## Structure du projet

```
bibliotheque/
│
├── app.py                  ← Application principale Flask
├── requirements.txt        ← Librairies Python nécessaires
│
└── templates/              ← Pages HTML
    ├── base.html           ← Modèle commun (navigation, style)
    ├── index.html          ← Tableau de bord
    ├── inscrits.html       ← Liste des inscrits
    ├── ajouter_inscrit.html← Formulaire ajout inscrit
    ├── emprunts.html       ← Liste des emprunts
    ├── ajouter_emprunt.html← Formulaire nouvel emprunt
    ├── alertes.html        ← Alertes retards > 10 jours
    ├── stats.html          ← Statistiques auteurs
    └── erreur.html         ← Page d'erreur
```

## ⚙️ Installation et lancement

### Étape 1 — Installer Python (si pas déjà fait)
Télécharge Python sur https://www.python.org (version 3.8 ou plus)

### Étape 2 — Installer les dépendances
Ouvre un terminal dans le dossier `bibliotheque/` et tape :
```bash
pip install -r requirements.txt
```

### Étape 3 — Configurer la base de données
Ouvre `app.py` et modifie ces lignes avec tes identifiants MySQL :
```python
DB_CONFIG = {
    'host':     'localhost',
    'user':     'root',        # ← ton utilisateur MySQL
    'password': '',            # ← ton mot de passe MySQL
    'database': 'bibliotheque'
}
```

### Étape 4 — Lancer l'application
```bash
python app.py
```

### Étape 5 — Ouvrir dans le navigateur
Va sur : http://127.0.0.1:5000

## 🗺️ Pages disponibles

| URL | Description |
|-----|-------------|
| `/` | Tableau de bord avec statistiques |
| `/inscrits` | Liste de tous les inscrits |
| `/inscrits/ajouter` | Formulaire ajout inscrit |
| `/emprunts` | Liste des emprunts (en cours + rendus) |
| `/emprunts/ajouter` | Formulaire nouvel emprunt |
| `/emprunts/retour/<id>` | Enregistrer un retour (déclenche trigger) |
| `/alertes` | Inscrits en retard > 10 jours |
| `/stats` | Statistiques par auteur |
