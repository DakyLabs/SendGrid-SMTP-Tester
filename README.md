# SendGrid SMTP Tester 📬

Herramienta web para probar tu **API Key de SendGrid** y enviar correos de prueba, por **SMTP** (los tres puertos oficiales) o por la **Web API v3** (HTTPS).

## Tecnología
- **Python 3.11** + Flask (sin dependencias pesadas, `smtplib` y `urllib` ya vienen incluidos)
- **Docker + Docker Compose** (un solo comando para levantar)
- Interfaz web moderna, dark mode

---

## 🚀 Inicio Rápido (Docker — Recomendado)

### Requisitos previos
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado y corriendo
- Una cuenta gratuita en [SendGrid](https://signup.sendgrid.com/)

### 1. Clonar e iniciar

```bash
git clone https://github.com/DakyLabs/SendGrid-SMTP-Tester.git
cd SendGrid-SMTP-Tester
docker compose up --build
```

### 2. Abrir en el navegador

👉 [http://localhost:8888](http://localhost:8888)

### 3. Detener la aplicación

`Ctrl+C` en la terminal, o desde otra terminal:

```bash
docker compose down
```

---

## ✉️ Cómo enviar tu primer correo

### Paso 1 — Crea tu API Key
1. Entra a [SendGrid → Settings → API Keys](https://app.sendgrid.com/settings/api_keys)
2. Click **Create API Key** → nombre libre → permiso **"Mail Send"** (Full Access)
3. **Copia la key** (`SG.xxxxxxxx...`) — solo se muestra una vez

### Paso 2 — Verifica un sender
SendGrid **no permite enviar** desde correos sin verificar.

1. Ve a [Sender Authentication → Single Sender Verification](https://app.sendgrid.com/settings/sender_auth/senders)
2. Agrega tu correo (ej: `tucorreo@gmail.com`) y confirma desde tu bandeja

### Paso 3 — Prueba en la app
1. Abre [http://localhost:8888](http://localhost:8888)
2. Pega tu **API Key** en el campo correspondiente
3. Selecciona el **puerto** (recomendado: **587**)
4. Click **"Probar Conexión"** para verificar que la key funcione (no envía correos)
5. Cambia a la pestaña **"Enviar Email"**:
   - **From:** el correo verificado en el Paso 2
   - **To:** cualquier destinatario
   - **Asunto / Mensaje:** lo que quieras
6. Click **"Enviar"** ✅

### Paso 4 — Prueba con la Web API (opcional)
Si SMTP ya funcionó, la misma API Key sirve para la Web API v3 (`api.sendgrid.com`, HTTPS 443). Útil si tu red bloquea los puertos SMTP.

1. Abre la pestaña **"🌐 Web API v3"** (el selector de puerto se oculta: no aplica)
2. **"Validar API Key"** consulta `GET /v3/scopes` y confirma que la key tiene el permiso `mail.send`, sin enviar nada
3. En **"Enviar Email vía Web API"** llena From/To (se copian de la pestaña SMTP si ya los escribiste)
4. Opcional: marca **Sandbox mode** para que SendGrid valide el request **sin entregar** el correo (responde HTTP 200)
5. Click **"Enviar vía API"** → un envío real responde **HTTP 202** y muestra el `X-Message-Id` ✅

---

## 🐍 Modo Local (sin Docker) — opcional

> Solo necesitas esto si **no quieres usar Docker**. Si ya usas Docker, ignora esta sección.

```bash
git clone https://github.com/DakyLabs/SendGrid-SMTP-Tester.git
cd SendGrid-SMTP-Tester/app
pip install flask
python app.py
```

Luego abre 👉 [http://localhost:8080](http://localhost:8080)

### ⚠️ ¿Por qué cambia el puerto? (8888 vs 8080)

Esta es la pregunta más común. La app **siempre** corre internamente en el puerto **8080**, pero según cómo la ejecutes, el puerto que abres en el navegador cambia:

| Cómo lo ejecutas | Puerto en tu navegador | Por qué |
|---|---|---|
| **Docker** (`docker compose up`) | **8888** | Docker mapea `8888 → 8080` (definido en [`docker-compose.yml`](docker-compose.yml)). Tú entras por el 8888, Docker reenvía al 8080 dentro del contenedor. |
| **Python directo** (`python app.py`) | **8080** | No hay Docker en medio, Flask escucha directo en el 8080 de tu máquina. |

👉 **Resumen:** si seguiste el "Inicio Rápido" con Docker, abre **8888**. Si corriste `python app.py`, abre **8080**.

---

## 🔌 Puertos SMTP Soportados

| Puerto | Protocolo | Recomendado |
|--------|-----------|-------------|
| **587** | STARTTLS | ✅ Sí |
| **465** | SSL/TLS | ✅ Sí |
| **25** | Plain/STARTTLS | ⚠️ Casi siempre bloqueado por ISPs |

---

## ❓ Errores Comunes

| Error | Causa | Solución |
|-------|-------|----------|
| `Authentication failed` | API Key inválida o sin permisos | Crea una nueva con permiso **Mail Send** |
| `Timeout` | Puerto bloqueado por firewall/ISP | Prueba puerto **587** o **465** |
| `Recipient refused` / `From address not verified` | El `From` no está verificado en SendGrid | Verifica el sender (ver Paso 2 arriba) |
| `Connection refused on port 25` | Tu ISP/firewall bloquea ese puerto | Usa **587** o **465** |
| El navegador no carga `localhost:8888` | Docker no está corriendo | Inicia Docker Desktop |
| `HTTP 401` (Web API) | API Key inválida, expirada o revocada | Revisa o recrea la key |
| `HTTP 403` (Web API) | From no verificado o key sin permiso **Mail Send** | Verifica el sender (Paso 2) o los permisos de la key |

---

## 🔒 Seguridad

> **Nunca compartas ni subas tu API Key a Git.** Esta herramienta corre **localmente** en tu máquina, la key viaja solo a SendGrid (`smtp.sendgrid.net` o `api.sendgrid.com`), y **no se almacena nada** (ni en logs, ni en disco).

---

## 📜 Licencia

MIT — ver [LICENSE](LICENSE).
