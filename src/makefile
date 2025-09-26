test:
	python manage.py test -v 2

run:
	python manage.py runserver

migrate:
	python manage.py makemigrations
	python manage.py migrate

gunicorn:
	gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4

loaddata:
	python manage.py flush --no-input
	python manage.py loaddata ../fixtures/dump.json