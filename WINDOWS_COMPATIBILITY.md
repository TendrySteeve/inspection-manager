# Windows Compatibility Check — Inspection Manager

**Date :** 2026-12-04  
**Sprint :** 10 — Build Windows  
**Tâche :** T10-001

---

## 1. Dépendances Python (requirements.txt)

| Dépendance | Version | Compatibilité Windows | Notes |
|------------|---------|----------------------|-------|
| PyQt6 | 6.7.1 | ✅ Complète | Support natif Windows |
| SQLAlchemy | 2.0.34 | ✅ Complète | ORM cross-platform |
| matplotlib | 3.9.2 | ✅ Complète | Backend 'Agg' utilisé (non-interactif) |
| openpyxl | 3.1.5 | ✅ Complète | Pure Python |
| pyinstaller | 6.15.0 | ✅ Complète | Génère .exe Windows |
| pytest | 8.3.3 | ✅ Complète | Tests cross-platform |
| pytest-qt | 4.4.0 | ✅ Complète | Nécessite Qt installé |
| bcrypt | 4.2.1 | ✅ Complète | Wheels Windows disponibles |

**Conclusion :** Toutes les dépendances ont des wheels Windows officiels sur PyPI. Aucun risque de compilation.

---

## 2. Gestion des chemins de fichiers

### Emplacement données utilisateur (`app/config/settings.py`)

```python
@property
def data_dir(self) -> Path:
    if os.name == 'nt':  # Windows
        base = Path(os.environ.get('APPDATA', Path.home() / 'AppData' / 'Roaming'))
    else:  # Linux/macOS
        base = Path.home() / '.local' / 'share'
    path = base / 'InspectionManager'
    path.mkdir(parents=True, exist_ok=True)
    return path
```

**Résultat :**
- **Linux :** `~/.local/share/InspectionManager/`
- **Windows :** `%APPDATA%\InspectionManager\` (ex: `C:\Users\<user>\AppData\Roaming\InspectionManager\`)

✅ **Compatible** — Utilise `os.name` et variables d'environnement standard.

### Base de données SQLite
- Chemin : `data_dir / 'inspection_manager.db'`
- URL SQLAlchemy : `sqlite:///<chemin_absolu>`
- Option `check_same_thread=False` pour SQLite (requis sur tous les OS)

✅ **Compatible** — SQLite est cross-platform, fichier unique portable.

### Logs
- Répertoire : `data_dir / 'logs'`
- Fichier : `inspection_manager.log`
- Rotation quotidienne via `TimedRotatingFileHandler`

✅ **Compatible** — Géré par `settings.data_dir`.

### Sauvegardes
- Script : `scripts/backup_db.py`
- Répertoire : `data_dir / 'backups'`
- Utilise `shutil.copy2()` (cross-platform)

✅ **Compatible** — Dépend de `settings.data_dir`.

---

## 3. Code spécifique à l'OS

### Recherche de code platform-dependent
```bash
grep -r "os.name\|sys.platform\|platform\." app/ --include="*.py"
```
**Résultat :** Seul `app/config/settings.py` utilise `os.name == 'nt'` pour le répertoire de données.

### Commandes shell / subprocess
```bash
grep -r "subprocess\|shutil\|os.system\|Popen" app/ --include="*.py"
```
**Résultat :** Aucun dans `app/`. Le script `scripts/backup_db.py` utilise `shutil.copy2()` uniquement.

---

## 4. Ressources graphiques (icônes, images)

### Utilisation actuelle
- **Icônes :** Emoji Unicode (📊 📋 ⚙️ 🏢 🔴 ⚠️ ⏱️ 📈) rendus via `QLabel` + police `"Segoe UI Emoji"`
- **Images :** Aucune (pas de `.ico`, `.png`, `.svg` dans le projet)
- **Polices :** Système uniquement (`Segoe UI`, `Segoe UI Emoji`, `Calibri`)

### Risque identifié
| Élément | Risque | Mitigation |
|---------|--------|------------|
| Police `Segoe UI Emoji` | Windows uniquement | Sur Linux, les emoji s'affichent si police emoji installée (Noto Color Emoji). Prévoir fallback ou tester. |
| Icône fenêtre (.ico) | Absente | Ajouter `app_icon.ico` dans ressources pour PyInstaller (`--icon=app_icon.ico`) |

---

## 5. Matplotlib — Backend graphique

```python
# app/presentation/windows/dashboard_window.py
import matplotlib
matplotlib.use('Agg')  # Backend non-interactif
```

✅ **Compatible** — Backend 'Agg' génère des images raster (PNG) sans GUI, fonctionne sur Windows sans affichage.

---

## 6. PyQt6 — Considérations Windows

| Point | État | Notes |
|-------|------|-------|
| `QApplication` | ✅ | Standard |
| `QSystemTrayIcon` | ⚠️ Non utilisé | Si ajouté plus tard, vérifier Windows |
| High DPI scaling | ⚠️ Non configuré | Ajouter `QApplication.setHighDpiScaleFactorRoundingPolicy` si nécessaire |
| WebEngine | ❌ Non utilisé | Évite dépendance lourde |

---

## 7. Points à vérifier sur Windows réel (post-build)

| # | Point | Criticité | Test prévu |
|---|-------|-----------|------------|
| 1 | Lancement `.exe` sans console | P0 | Build PyInstaller `--noconsole` |
| 2 | Création DB dans `%APPDATA%` | P0 | Premier lancement |
| 3 | Écriture logs dans `%APPDATA%\logs` | P0 | Vérifier fichier log |
| 4 | Sauvegarde/restauration DB | P0 | Script `backup_db.py` |
| 5 | Export Excel (openpyxl) | P0 | Génération `.xlsx` |
| 6 | Graphiques Matplotlib (Agg) | P0 | Dashboard → graphiques |
| 7 | Rendu emoji (Segoe UI Emoji) | P1 | Vérifier affichage icônes dashboard |
| 8 | Persistance DB après redémarrage | P0 | Fermer/rouvrir app |
| 9 | Installation Inno Setup | P1 | Si installateur créé |
| 10 | Mise à jour (conservation DB) | P1 | Simuler mise à jour |

---

## 8. Résumé

| Critère | Statut |
|---------|--------|
| Dépendances compatibles Windows | ✅ |
| Chemins Linux identifiés/ traités | ✅ (via `os.name`) |
| Emplacement DB compatible Windows | ✅ (`%APPDATA%`) |
| Risques documentés | ✅ (ci-dessus) |

**Conclusion :** Le code est **compatible Windows** sans modification majeure. Les seuls points d'attention sont le rendu des emoji (police) et l'ajout d'une icône `.ico` pour l'exécutable.

---

## 9. Prochaines étapes (T10-002, T10-003)

1. **T10-002** : Centraliser résolution chemins ressources pour PyInstaller (`sys._MEIPASS` vs dev)
2. **T10-003** : Créer fichier `.spec` PyInstaller avec :
   - Point d'entrée : `main.py`
   - Mode `--noconsole` (GUI)
   - Icône `.ico` (à créer)
   - Datas : aucun fichier externe requis (emoji = Unicode)
   - Hidden imports : vérifier PyQt6, matplotlib, openpyxl, bcrypt