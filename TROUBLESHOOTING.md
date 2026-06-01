# ⚙️ GUIDE DE DÉPANNAGE

## ❌ Erreurs Courantes et Solutions

### 1. "Module 'django' not found"

**Problème:** Django n'est pas installé

**Solution:**
```bash
pip install -r requirements.txt
```

Ou directement:
```bash
pip install Django==4.2.0
```

---

### 2. "db.sqlite3 does not exist"

**Problème:** La base de données n'existe pas

**Solution:**
```bash
python manage.py migrate
```

Cela crée db.sqlite3 avec la structure complète.

---

### 3. "No migration named..."

**Problème:** Les migrations n'ont pas été générées

**Solution:**
```bash
python manage.py makemigrations receptionist
python manage.py migrate
```

---

### 4. "No such table: receptionist_client"

**Problème:** Les tables n'existent pas dans la BD

**Solution:**
```bash
python manage.py migrate
```

Si le problème persiste:
```bash
rm db.sqlite3
python manage.py migrate
```

---

### 5. "table auth_user does not exist"

**Problème:** Tables de base Django manquantes

**Solution:**
```bash
python manage.py migrate
```

---

### 6. "ImportError: cannot import name 'models'"

**Problème:** Le fichier models.py n'existe pas ou est mal nommé

**Vérification:**
```bash
ls receptionist/models.py
```

Doit exister et contenir les classes du modèle.

---

### 7. "No administrators found"

**Problème:** Pas de superutilisateur créé

**Solution:**
```bash
python manage.py createsuperuser
```

Suivre les prompts pour créer un utilisateur admin.

---

### 8. "Port 8000 already in use"

**Problème:** Le port 8000 est déjà utilisé

**Solutions:**

Option 1 - Utiliser un autre port:
```bash
python manage.py runserver 8080
```

Option 2 - Tuer le processus (Windows):
```bash
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

Option 2 - Tuer le processus (Linux/Mac):
```bash
lsof -i :8000
kill -9 <PID>
```

---

### 9. "TemplateDoesNotExist at /admin/"

**Problème:** Les templates ne sont pas trouvés

**Vérification:**
```bash
ls -R templates/
```

Doit exister:
- templates/base.html
- templates/receptionist/

Si manquant, réexécuter la création des fichiers.

---

### 10. "CSRF verification failed"

**Problème:** Token CSRF invalide dans un formulaire

**Solution:**
- Assurez-vous que `{% csrf_token %}` est présent dans les formulaires POST
- Le template base.html le fournit

---

### 11. "IntegrityError: UNIQUE constraint failed"

**Problème:** Un enregistrement avec ce numéro existe déjà

**Exemple:** Créer une chambre avec numéro "101" qui existe

**Solution:**
- Utiliser un numéro unique
- Ou supprimer l'enregistrement existant dans admin

---

### 12. "Chambre.DoesNotExist"

**Problème:** La chambre demandée n'existe pas

**Solution (dans l'admin):**
1. Aller à http://localhost:8000/admin/receptionist/chambre/
2. Créer une chambre
3. Exécuter setup_initial.py

---

### 13. "Client.DoesNotExist"

**Problème:** Le client n'existe pas

**Solution (dans l'admin):**
1. Aller à http://localhost:8000/admin/receptionist/client/
2. Ajouter un client
3. Utiliser ce client pour la réservation

---

### 14. "Erreur de syntaxe Python"

**Problème:** Fichier models.py ou views.py mal formaté

**Vérification:**
```bash
python -m py_compile receptionist/models.py
python -m py_compile receptionist/views.py
```

Si erreur, consulter le fichier mentionné.

---

### 15. "ModuleNotFoundError: No module named 'dateutil'"

**Problème:** Le package dateutil n'est pas installé

**Solution:**
```bash
pip install python-dateutil
```

---

## 🔧 CONFIGURATION PROBLÉMATIQUE

### Email ne marche pas

Dans settings.py, email n'est pas configuré pour développement.
C'est normal! Les emails ne s'envoient que en production.

### Fichiers statiques non trouvés

Pour le développement, utiliser:
```bash
python manage.py runserver
```

Django sert les fichiers statiques automatiquement.

Pour la production, voir settings.py.

---

## 🧪 TESTS RAPIDES DE VÉRIFICATION

### Vérifier Django
```bash
python -c "import django; print(django.VERSION)"
```

Doit afficher: (4, 2, 0, 'final', 0)

### Vérifier les modèles
```bash
python manage.py check
```

Doit afficher: "System check identified no issues"

### Vérifier la BD
```bash
python manage.py dbshell
.tables
```

Doit lister les tables.

### Vérifier les URLs
```bash
python manage.py show_urls
```

Doit lister ~15 URLs.

---

## 📋 CHECKLIST DE DIAGNOSTIC

Avant de demander de l'aide:

- [ ] Python 3.8+ ? `python --version`
- [ ] Django 4.2 ? `pip list | grep Django`
- [ ] Migrations appliquées ? `python manage.py migrate`
- [ ] BD créée ? `ls db.sqlite3`
- [ ] Superutilisateur ? `python manage.py shell` → `from django.contrib.auth.models import User; print(User.objects.all())`
- [ ] Réceptionist app créée ? `ls receptionist/`
- [ ] Models.py existe ? `ls receptionist/models.py`
- [ ] Templates existe ? `ls -R templates/`
- [ ] Pas d'erreurs migration ? `python manage.py migrate`
- [ ] Serveur démarre ? `python manage.py runserver`

---

## 🆘 SI RIEN NE MARCHE

**Solution nucléaire (réinitialise tout):**

```bash
# 1. Supprimer la BD
rm db.sqlite3

# 2. Supprimer les migrations
rm receptionist/migrations/00*.py

# 3. Recréer tout
python manage.py makemigrations receptionist
python manage.py migrate
python manage.py createsuperuser
python setup_initial.py

# 4. Tester
python manage.py runserver
```

Puis accédez à http://localhost:8000/admin/

---

## 📞 INFORMATIONS À FOURNIR EN CAS DE PROBLÈME

Si vous avez toujours un problème, fournir:

1. La version Python: `python --version`
2. La version Django: `pip list | grep Django`
3. Le message d'erreur complet (copier-coller)
4. Le fichier qui pose problème (models.py, views.py, etc.)
5. La commande que vous exécutiez
6. Le résultat de: `python manage.py check`

---

## ✅ VÉRIFICATIONS FINALES

Avant de considérer que tout fonctionne:

```bash
# 1. Naviguer au dossier du projet
cd e:\Cours\L3\UML_L3\bpmn_hotel

# 2. Activer l'environnement virtuel
source venv/Scripts/activate  # Windows: venv\Scripts\activate

# 3. Vérifier la syntaxe
python -m py_compile hotel/settings.py
python -m py_compile receptionist/models.py
python -m py_compile receptionist/views.py

# 4. Vérifier Django
python manage.py check

# 5. Lancer le serveur
python manage.py runserver

# 6. Accéder à:
# http://localhost:8000/admin/
# http://localhost:8000/
```

---

**Bon debugging! 🐛**
