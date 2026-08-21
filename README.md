# geovaneink-back

API Django 6 + DRF + JWT para o site Geovane Ink. Banco PostgreSQL via Supabase (`DATABASE_URL`); SQLite em dev se a variável estiver vazia.

## Requisitos

- Python 3.12+
- Conta Supabase (produção)

## Instalação

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py runserver 8000
```

Health check: `http://localhost:8000/api/v1/health/`

## Endpoints

| Método | Rota | Auth |
|---|---|---|
| GET | `/api/v1/health/` | público |
| POST | `/api/v1/auth/register/` | público |
| POST | `/api/v1/auth/token/` | público (`email`, `password`) |
| POST | `/api/v1/auth/token/refresh/` | público |
| GET | `/api/v1/auth/me/` | `Authorization: Bearer` |

## Supabase

1. Crie um projeto no [Supabase](https://supabase.com).
2. Copie a connection string **Session pooler** para `DATABASE_URL`.
3. (Opcional) Preencha `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY` para storage remoto; senão os uploads ficam em `media/`.
4. Rode `python manage.py migrate`.

## CORS / Vercel

`CORS_ALLOWED_ORIGINS` aceita o domínio do front. Origens `*.vercel.app` já estão liberadas por regex.
