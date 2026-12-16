.PHONY: test api web
test:
	python -m pytest -q
api:
	python -m uvicorn app.main:app --app-dir services/api --reload
web:
	cd apps/web && npm run dev
