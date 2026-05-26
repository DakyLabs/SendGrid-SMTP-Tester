# SendGrid SMTP Tester 📬

Herramienta web para probar tu **API Key de SendGrid** via SMTP y enviar correos de prueba, con soporte para los tres puertos oficiales.

## Tecnología
- **Python 3.11** + Flask (sin dependencias pesadas, `smtplib` ya viene incluido)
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
| `Connection refused` | Docker no está corriendo | Inicia Docker Desktop |

---

## 🔒 Seguridad

> **Nunca compartas ni subas tu API Key a Git.** Esta herramienta corre **localmente** en tu máquina, la key viaja solo a `smtp.sendgrid.net`, y **no se almacena nada** (ni en logs, ni en disco).

---

## 📜 Licencia

MIT — ver [LICENSE](LICENSE).
