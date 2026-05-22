# redmeu

**redmeu** es un servidor MCP (Model Context Protocol) para la API REST de Redmine. Permite a asistentes de IA como opencode interactuar directamente con tu instancia de Redmine para gestionar proyectos, issues, tiempo y más.

## Características

- Listar y obtener proyectos de Redmine
- CRUD completo de issues (crear, leer, actualizar, eliminar)
- Filtrar issues por proyecto, estado, usuario asignado, tracker
- Gestión de tiempo (listar y registrar horas)
- Consultar trackers, estados, versiones y miembros de proyectos
- Información del usuario autenticado

## Requisitos

- Python >= 3.10
- Una instancia de Redmine con API habilitada
- API Key de Redmine

## Instalación

### Con pip (recomendado)

```bash
pip install redmeu
```

### Con pipx (aislado, recomendado para CLI)

```bash
pipx install redmeu
```

### Desde fuente

```bash
git clone https://github.com/sonjavierff/redmeu.git
cd redmeu
pip install -e .
```

## Configuración

El servidor necesita dos variables de entorno:

| Variable          | Descripción                       | Ejemplo                          |
|-------------------|-----------------------------------|----------------------------------|
| `REDMINE_URL`     | URL base de tu instancia Redmine  | `https://redmine.tuempresa.com`  |
| `REDMINE_API_KEY` | API key de tu usuario en Redmine  | `abcdef1234567890`               |

### Obtener API Key en Redmine

1. Inicia sesión en tu Redmine
2. Ve a "Mi cuenta" (My account)
3. En la sección "API" haz clic en "Mostrar" (Show) o genera una nueva clave

## Uso con opencode

Añade el servidor a tu archivo de configuración de opencode (`~/.config/opencode/opencode.jsonc`):

```json
{
  "mcp": {
    "redmeu": {
      "type": "local",
      "command": ["redmeu"],
      "args": [],
      "env": {
        "REDMINE_URL": "https://redmine.tuempresa.com",
        "REDMINE_API_KEY": "tu-api-key"
      },
      "enabled": true
    }
  }
}
```

Reinicia opencode y el servidor estará disponible.

### Uso standalone

```bash
REDMINE_URL=https://redmine.tuempresa.com REDMINE_API_KEY=tu-api-key redmeu
```

## Herramientas disponibles

| Herramienta                     | Descripción                                       |
|---------------------------------|---------------------------------------------------|
| `list_projects`                 | Lista proyectos de Redmine                        |
| `get_project`                   | Obtiene un proyecto por ID                        |
| `list_issues`                   | Lista issues con filtros                          |
| `get_issue`                     | Obtiene un issue por ID                           |
| `create_issue`                  | Crea un nuevo issue                               |
| `update_issue`                  | Actualiza un issue existente                      |
| `delete_issue`                  | Elimina un issue                                  |
| `list_time_entries`             | Lista entradas de tiempo                          |
| `create_time_entry`             | Registra horas en un issue o proyecto             |
| `list_time_entry_activities`    | Lista tipos de actividad para tiempo              |
| `get_my_account`                | Información del usuario autenticado               |
| `list_trackers`                 | Lista trackers disponibles                        |
| `list_issue_statuses`           | Lista estados de issue                            |
| `list_versions`                 | Lista versiones de un proyecto                    |
| `list_memberships`              | Lista miembros de un proyecto                     |

## Licencia

[GPLv3](LICENSE)
