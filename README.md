# SendGrid SMTP Tester 📬

Herramienta web para probar tu **API Key de SendGrid** via SMTP, con soporte para los tres puertos oficiales.

## Tecnología
- **Python 3.11** + Flask (sin dependencias pesadas, `smtplib` ya viene incluido)
- **Docker + Docker Compose** (un solo comando para levantar)
- Interface web moderna, dark mode

---

## 🚀 Inicio Rápido (Docker — Recomendado)

### Requisitos
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado y corriendo

### 1. Iniciar la aplicación

```bash
cd sendGridSMTP
docker compose up --build
```

### 2. Abrir en el navegador

```
http://localhost:8888
```

### 3. Probar

1. Pega tu **API Key** de SendGrid (`SG.xxxx...`)
2. Selecciona el **puerto** (recomendado: **587**)
3. Click **"Probar Conexión"** — sin enviar correos
4. O usa la pestaña **"Enviar Email"** para mandar un correo real

---

## 🐍 Modo Local (sin Docker)

```bash
cd app
pip install flask
python app.py
```

---

## 🔌 Puertos Soportados

| Puerto | Protocolo | Recomendado |
|--------|-----------|-------------|
| **587** | STARTTLS | ✅ Sí |
| **465** | SSL/TLS | ✅ Sí |
| **25** | Plain/STARTTLS | ⚠️ Puede estar bloqueado |

---

## ❓ Errores Comunes

| Error | Causa | Solución |
|-------|-------|---------|
| `Authentication failed` | API Key inválida | Verifica permisos "Mail Send" |
| `Timeout` | Puerto bloqueado | Cambia el puerto |
| `Recipient refused` | Email no verificado | Verifica el sender en SendGrid |

---

## 🔒 Seguridad

> **Nunca compartas tu API Key.** Esta herramienta corre localmente y no almacena ningún dato.

---

## 📜 Licencia

Este proyecto está bajo la licencia **MIT**. Ver [LICENSE](LICENSE) para más detalles.
