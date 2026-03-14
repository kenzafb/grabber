# Grabber - Gestionnaire de Parc Informatique

> Système de collecte et gestion automatisée d'inventaire matériel pour parc informatique.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.13-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.129-009688.svg)](https://fastapi.tiangolo.com/)

---

## Vue d'ensemble

**Grabber** automatise la collecte d'informations matérielles et logicielles d'un parc de machines Linux. Un script Bash collecte les données (CPU, RAM, disques, partitions, etc.) et les envoie à une API REST qui :
- Stocke les informations en base PostgreSQL
- Expose une interface web de consultation
- Permet de gérer les employés et leurs ordinateurs assignés

**Cas d'usage :** Inventaire automatisé, suivi du matériel, attribution des machines aux employés.

---

## Stack technique

| Composant | Technologie |
|-----------|------------|
| **Backend** | FastAPI 0.129 + SQLModel |
| **Base de données** | PostgreSQL 18 |
| **Templates** | Jinja2 |
| **Conteneurisation** | Docker + Docker Compose |
| **Reverse Proxy** | Caddy 2 |
| **CMS (bonus)** | WordPress + MariaDB |
| **Collecte** | Bash + `lsblk`, `lscpu`, `dmidecode`, `jq` |

---

## Structure du projet
```
grabber/
├── gbapp/                      # Application FastAPI
│   ├── app.py                  # Routes API et logique métier
│   ├── models.py               # Modèles de données (Ordinateur, Employee, Partition)
│   ├── forms.py                # Schémas de validation Pydantic
│   ├── requirements.txt        # Dépendances Python
│   ├── Dockerfile              # Image Docker de l'application
│   ├── compose.yml             # Stack Grabber + PostgreSQL
│   ├── templates/              # Templates HTML (Jinja2)
│   │   ├── ordis_list.html     # Liste des ordinateurs
│   │   ├── ordi.html           # Détails d'un ordinateur
│   │   ├── employees_list.html # Liste des employés
│   │   ├── employee_form.html  # Formulaire création employé
│   │   ├── employee_edit.html  # Formulaire modification employé
│   │   └── assign_ordi.html    # Association employé-ordinateur
│   └── static/                 # Fichiers CSS/JS (vide pour l'instant)
│
├── wp/                         # WordPress (CMS bonus)
│   └── compose.yml             # Stack WordPress + MariaDB
│
├── compose.yml                 # Reverse Proxy Caddy (racine)
├── Caddyfile                   # Configuration Caddy
├── grabber.sh                  # Script de collecte système (Bash)
├── .gitignore                  # Fichiers ignorés par Git
└── README.md                   # Ce fichier
```

---

## Fonctionnalités

### 📊 Collecte automatique
- Informations **hardware** : CPU, RAM, GPU, carte mère, châssis
- Informations **software** : OS, kernel, architecture, environnement
- **Partitions** : liste détaillée avec type FS, taille, point de montage
- Envoi en JSON via HTTP POST

### 🗂️ Gestion du parc
- **Liste des ordinateurs** avec filtres et recherche
- **Fiche détaillée** par machine (hardware + software + partitions)
- **Suppression** d'ordinateurs

### 👥 Gestion des employés
- **Création** et **modification** d'employés
- **Association Many-to-Many** : un employé peut avoir plusieurs ordis, un ordi peut être partagé
- **Interface dédiée** pour assigner/retirer des machines

### 🔄 Architecture distribuée
- **API REST** découplée du script de collecte
- **Reverse proxy** pour servir plusieurs apps (`grabber.local`, `wp.local`)
- **Conteneurisation complète** pour portabilité

---

## Installation et déploiement

### Prérequis

- **Docker** et **Docker Compose** installés ([guide](https://docs.docker.com/get-docker/))
- Accès `sudo` pour exécuter `grabber.sh`
- **jq** installé sur les machines clientes : `sudo apt install jq`

### Configuration DNS locale

Ajouter dans `/etc/hosts` (nécessite `sudo`) :
```bash
echo "127.0.0.1 grabber.local wp.local" | sudo tee -a /etc/hosts
```

### Déploiement complet (toutes les apps)
```bash
# 1. Lancer Grabber + PostgreSQL
cd gbapp/
docker compose up -d

# 2. Lancer WordPress + MariaDB (optionnel)
cd ../wp/
docker compose up -d

# 3. Lancer Caddy (reverse proxy)
cd ..
docker compose up -d

# 4. Vérifier que tout tourne
docker compose ps
```

**Accès aux applications :**

- **Grabber** : [http://grabber.local](http://grabber.local)
- **WordPress** : [http://wp.local](http://wp.local)

### Déploiement simple (juste Grabber)

Si tu veux seulement l'application Grabber sans WordPress ni Caddy :
```bash
cd gbapp/
docker compose up -d

# Accessible sur http://localhost:8000
```

---

## Collecte des données

Depuis une **machine cliente** (à inventorier), exécuter :
```bash
# Télécharger le script
wget http://grabber.local/grabber.sh  # ou copier manuellement
chmod +x grabber.sh

# Lancer la collecte (remplacer par l'IP réelle du serveur)
sudo ./grabber.sh 192.168.1.100
```

**Ce que fait le script :**
1. Collecte les infos système (CPU, RAM, disques, partitions, etc.)
2. Génère un JSON
3. Envoie via `curl` à `http://<IP>:8000/endpoint`
4. Les données apparaissent dans l'interface web

---

##  Développement local (sans Docker)

### 1. Créer un environnement virtuel
```bash
cd gbapp/
python3 -m venv gbvenv
source gbvenv/bin/activate  # Sur Windows : gbvenv\Scripts\activate
```

### 2. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 3. Lancer l'application
```bash
# L'app détecte automatiquement l'absence de PostgreSQL et utilise SQLite
python3 app.py

# Accessible sur http://localhost:8000
```

### 4. Désactiver l'environnement
```bash
deactivate
```

---

## Endpoints API

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| `GET` | `/` | Informations sur l'API |
| `GET` | `/ordis` | Liste des ordinateurs |
| `GET` | `/ordi/{id}` | Détails d'un ordinateur |
| `DELETE` | `/ordi/{id}/delete` | Supprimer un ordinateur |
| `GET` | `/employees` | Liste des employés |
| `GET` | `/employee/create` | Formulaire création employé |
| `POST` | `/employee/create` | Créer un employé |
| `GET` | `/employee/{id}/edit` | Formulaire modification |
| `POST` | `/employee/{id}/edit` | Modifier un employé |
| `GET` | `/employee/{id}/manage` | Gérer les ordis d'un employé |
| `POST` | `/employee/{id}/assign/{ordi_id}` | Assigner un ordi |
| `GET` | `/employee/{id}/remove/{ordi_id}` | Retirer un ordi |
| `POST` | `/endpoint` | **Recevoir les données de grabber.sh** |

---

## Contribution

Projet réalisé dans le cadre du cours **Administration Système et Réseaux** — CNAM 2025-2026.

---
