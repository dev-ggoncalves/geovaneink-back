# geovaneink-back

API Django 6 + DRF + JWT para o site Geovane Ink. Banco PostgreSQL via Supabase (`DATABASE_URL`); SQLite em dev se a variável estiver vazia.

## Requisitos

- Python 3.12+
- Projeto Supabase do Geovane Ink

## Instalação

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 8000
```

Health check: `http://localhost:8000/api/v1/health/`

## Produção

A API pública atual é `https://web-production-c07ea.up.railway.app`. No Vercel do front, `API_PROXY_URL` deve apontar para essa origem (o Next reescreve `/api` e `/media`).

Variáveis no host da API (nunca commitar): `SECRET_KEY`, `DATABASE_URL`, `SUPABASE_*`, `RESEND_API_KEY`, `DEBUG=False`, `ALLOWED_HOSTS=*`, `FRONTEND_URL=https://www.geovanetattoo.com`.

Área admin no front: `/login` (utilizador `is_staff`).

## Endpoints

| Método | Rota | Auth |
|---|---|---|
| GET | `/api/v1/health/` | público |
| GET | `/api/v1/contact/` | público |
| GET | `/api/v1/gallery/?kind=portfolio\|flash` | público |
| POST | `/api/v1/gallery/` | staff (multipart) |
| DELETE | `/api/v1/gallery/<id>/` | staff |
| POST | `/api/v1/quotes/` | público |
| GET | `/api/v1/admin/quotes/` | staff |
| POST | `/api/v1/admin/quotes/<id>/reply/` | staff |
| POST | `/api/v1/auth/token/` | público (`email`, `password`) |
| GET | `/api/v1/auth/me/` | Bearer |

## Orçamentos

Pedidos vão para `CONTACT_EMAIL` (Resend) e abrem WhatsApp `WHATSAPP_E164` (`353838613064`).

## Supabase

1. No projeto Geovane Ink: Settings → Database → **Session pooler** → `DATABASE_URL`
2. Settings → API → `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY`
3. `python manage.py migrate`
4. `python manage.py setup_supabase_storage`

Uploads usam o bucket `media`. Sem as chaves, o ficheiro fica em `media/` local.

## E-mail (Resend)

No modo teste, o Resend só envia para o e-mail da conta. Para entregar em `contato.geovaneink@gmail.com`, verifique um domínio em resend.com/domains e altere `DEFAULT_FROM_EMAIL`.
