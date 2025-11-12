# SocialMedia_Django

A compact Django-based social media sample application that provides tweets, user profiles, stories, and simple search. This repository is a learning / small-project reference built with Django and uses SQLite by default for development.

**Quick summary**
- **Framework:** Django
- **Apps:** `tweet`, `stories`
- **Database:** `db.sqlite3` (default development)
- **Static files:** `static/` (CSS and JS included)
- **Media uploads:** `media/` (`avatars/`, `journey_images/`, `photos/`)

**Features**
- **User authentication:** register, login, logout
- **Profiles:** edit and view user profiles (profile privacy flag present)
- **Tweets:** create, list, delete tweets, comment & like features
- **Stories:** create and list story entries with images
- **Search:** basic user search

**Project layout (key files/folders)**
- **`manage.py`**: Django CLI
- **`Smallproject/`**: Django project settings and root URL configuration
- **`tweet/`**: Tweet app (models, views, templates)
- **`stories/`**: Stories app (models, views, templates)
- **`templates/`**: Global templates (home, layout, registration)
- **`static/`**: CSS and JS assets
- **`media/`**: Uploaded files for development

## Requirements
- Python 3.8+ (3.11 tested/recommended)
- See `requirements.txt` for Python package dependencies

## Setup (Windows PowerShell)
1. Create and activate a virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Create / apply migrations:

```powershell
python manage.py migrate
```

4. (Optional) Create a superuser to access the admin site:

```powershell
python manage.py createsuperuser
```

5. Run the development server:

```powershell
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Media & Static files
- Uploaded files are stored in the `media/` folder. In development the default `settings.py` is configured to serve media when `DEBUG = True`.
- If you change `DEBUG = False` or deploy, configure a proper static/media hosting (S3, CDN, or webserver configuration).

## Tests
Run the Django test suite:

```powershell
python manage.py test
```

## Common development tasks
- Make migrations after model changes: `python manage.py makemigrations` then `python manage.py migrate`.
- Create fixtures or seed data using management commands or the admin site.

## Environment & configuration
- This project uses `Smallproject/settings.py`. For production deployments, extract secrets and configuration to environment variables or a separate `settings` module.
- Consider adding a `.env` and using `django-environ` or `python-decouple` for safer secret handling.

## Contributing
- Fork the repo, create a feature branch, add tests for new behavior, and open a pull request.
- Keep changes focused and well-documented.

## Next steps / TODO ideas
- Add automated CI (GitHub Actions) with tests and linting.
- Add more robust search and pagination for tweet lists.
- Add user follow/unfollow and feed aggregation.

