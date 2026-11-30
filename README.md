# Sistema de Turnos Medicos

Sistema web de gestion de turnos medicos desarrollado como **Proyecto Integrador**, utilizando Python, Flask y MySQL.

El objetivo del proyecto es facilitar la administracion de un centro medico mediante una aplicacion web que permite gestionar medicos, pacientes, especialidades, coberturas medicas y turnos, centralizando la informacion y mejorando la organizacion de la atencion.

##  Tecnologias utilizadas

### Backend
- Python 
- Flask
- Flask Blueprints
- API REST
- MySQL Connector
- python-dotenv
- PyJWT

### Frontend
- Python 
- Flask
- HTML5
- CSS3
- Jinja2
- Requests
- QR Code

### Base de datos e infraestructura
- MySQL 
- Docker
- Docker Compose

### Control de versiones
- Git
- GitHub

##  Funcionalidades principales

El sistema contempla la gestion de diferentes entidades del centro medico:

- **Especialidades:** administracion de las especialidades medicas.
- **Medicos:** registro, consulta, modificacion y eliminacion de medicos.
- **Pacientes:** gestion de informacion de pacientes.
- **Turnos:** gestion de turnos medicos.
- **Coberturas medicas:** administracion de obras sociales y coberturas.
- **Medicos y coberturas:** asociacion de medicos con las coberturas que aceptan.
- **Pacientes y coberturas:** asociacion de pacientes con sus respectivas coberturas.

Las operaciones de gestion se implementan mediante servicios y endpoints de la API REST.

##  Arquitectura del proyecto

El proyecto utiliza una arquitectura separada en dos aplicaciones: Backend y Frontend, junto con una base de datos MySQL.

### Backend

Desarrollado con Flask, es responsable de la logica de negocio, las validaciones y el acceso a la base de datos.

Su organizacion sigue una arquitectura por capas:

- **Routes:** reciben las solicitudes HTTP y definen los endpoints de la API.
- **Validators:** verifican que los datos recibidos sean correctos.
- **Services:** contienen la logica de negocio y coordinan las operaciones.
- **Repositories:** ejecutan las consultas SQL y realizan las operaciones sobre la base de datos.
- **Database:** administra la conexion con MySQL.

### Frontend

Desarrollado con Flask, se encarga de la interfaz grafica y de la interaccion con el usuario.

Se comunica con el Backend mediante solicitudes HTTP utilizando la libreria Requests y consume los endpoints de la API REST.

### Base de datos

Se utiliza MySQL como motor de base de datos relacional para almacenar y administrar la informacion del centro medico.

### Comunicacion entre componentes

El flujo general de una operacion es:

1. El usuario interactua con una pagina del Frontend.
2. El Frontend envia una solicitud HTTP al Backend.
3. Una ruta del Backend recibe la solicitud.
4. Se validan los datos recibidos.
5. El Service ejecuta la logica correspondiente.
6. El Repository interactua con la base de datos MySQL.
7. El Backend devuelve una respuesta JSON.
8. El Frontend procesa la respuesta y actualiza la interfaz.

##  Estructura del proyecto

La estructura general del proyecto es la siguiente:

```text
sistema_de_turnos_medicos/
│
├── backend/
│   ├── routes/
│   ├── services/
│   ├── repositories/
│   ├── validators/
│   ├── app.py
│   └── db.py
│
├── frontend/
│   ├── static/
│   │   ├── css/
│   │   └── img/
│   ├── templates/
│   └── app.py
│
├── db/
│   └── init.sql
│
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
└── README.md
```

*La estructura representa la organizacion general de los componentes del proyecto.*

#  Ejecucion con Docker

## Requisitos previos

Para ejecutar el proyecto mediante Docker es necesario tener instalado:

- Git.
- Docker.
- Docker Compose.

### 1. Clonar el repositorio

```bash
git clone https://github.com/Denis-vm/Sistema_de_turnos_medicos.git
```

Ingresar al directorio:

```bash
cd Sistema_de_turnos_medicos
```

### 2. Configurar las variables de entorno

Crear un archivo `.env` en la raiz del proyecto.

Ejemplo de configuracion:

```env
MYSQL_ROOT_PASSWORD=tu_password_root

DB_HOST=db
DB_PORT=3306
DB_USER=root
DB_PASSWORD=tu_password
DB_NAME=centro_medico
```

**Importante:**

- `DB_HOST=db` permite que el Backend encuentre MySQL dentro de la red de Docker.
- Las credenciales son valores de ejemplo.
- El archivo `.env` contiene informacion sensible y no debe subirse al repositorio.

### 3. Construir e iniciar los contenedores

Desde la raiz del proyecto ejecutar:

```bash
docker compose up -d --build
```

Este comando construye las imagenes e inicia los tres servicios:

| Servicio | Contenedor | Puerto |

| Base de datos | mysql_db | 3306 |
| Backend | flask_backend | 5001 |
| Frontend | flask_frontend | 5000 |

Docker Compose espera a que MySQL este saludable antes de iniciar el Backend.

### 4. Acceder al sistema

Una vez iniciados los servicios:

- Frontend: http://localhost:5000
- Backend: http://localhost:5001
- API REST: http://localhost:5001/api/v1

### 5. Verificar los contenedores

```bash
docker compose ps
```

Consultar los registros:

```bash
docker compose logs
```

Consultar los registros de un servicio especifico:

```bash
docker compose logs backend
docker compose logs frontend
docker compose logs db
```

## Comandos utiles de Docker

Iniciar los servicios:

```bash
docker compose up -d
```

Detener los servicios:

```bash
docker compose stop
```

Detener y eliminar los contenedores:

```bash
docker compose down
```

Reconstruir las imagenes:

```bash
docker compose up -d --build
```

Reiniciar los servicios:

```bash
docker compose restart
```

Eliminar tambien el volumen de MySQL:

```bash
docker compose down -v
```

**Importante:** `docker compose down -v` elimina los datos persistidos de la base de datos. Utilizarlounicamente cuando se quiera reiniciar completamente MySQL.

#  Ejecucion manual en Linux / WSL (sin Docker para las aplicaciones)

Tambien es posible ejecutar el Backend y el Frontend de manera independiente, utilizando Python y un entorno virtual.

En esta modalidad, las aplicaciones se ejecutan desde dos terminales diferentes y MySQL debe estar iniciado localmente o mediante Docker.

## 1. Clonar el repositorio

```bash
git clone https://github.com/Denis-vm/Sistema_de_turnos_medicos.git
```

Ingresar al directorio:

```bash
cd Sistema_de_turnos_medicos
```

## 2. Crear el entorno virtual

Desde la raiz del proyecto:

```bash
python3 -m venv .venv
```

Este comando crea un entorno virtual llamado `.venv`, donde se instalaran las dependencias del proyecto.

## 3. Activar el entorno virtual

En Linux / WSL:

```bash
source .venv/bin/activate
```

Cuando el entorno esta activo, aparecera `(.venv)` al comienzo de la terminal.

## 4. Instalar las dependencias

Con el entorno virtual activado:

```bash
pip install --upgrade pip
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

## 5. Configurar las variables de entorno

Crear el archivo `.env` en la raiz del proyecto:

```env
MYSQL_ROOT_PASSWORD=tu_password_root

DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=tu_password
DB_NAME=centro_medico
```

En esta modalidad se utiliza `DB_HOST=localhost` porque las aplicaciones se ejecutan fuera de los contenedores.

**Importante:** si se utiliza Docker solamente para MySQL, iniciar la base de datos con:

```bash
docker compose up -d db
```

De esta manera, MySQL queda disponible en el puerto 3306 del equipo.

## 6. Ejecutar el Backend

Abrir una terminal desde la raiz del proyecto.

Activar el entorno virtual:

```bash
source .venv/bin/activate
```

Ejecutar el Backend:

```bash
python -m backend.app
```

El Backend estara disponible en:

```text
http://localhost:5001
```

La API REST utiliza el prefijo:

```text
http://localhost:5001/api/v1
```

## 7. Ejecutar el Frontend

Abrir una segunda terminal desde la raiz del proyecto.

Activar el mismo entorno virtual:

```bash
source .venv/bin/activate
```

Ejecutar el Frontend:

```bash
python -m frontend.app
```

El Frontend estara disponible en:

```text
http://localhost:5000
```

Ingresar desde el navegador:

http://localhost:5000

## 8. Finalizar la ejecucion

Para detener cada aplicacion, presionar:

```bash
CTRL + C
```

Para salir del entorno virtual:

```bash
deactivate
```

**Importante:** para que el sistema funcione correctamente, deben estar ejecutandose MySQL, el Backend y el Frontend.

#  API REST

El Backend expone sus funcionalidades mediante endpoints REST que permiten realizar operaciones HTTP.

Prefijo general:

```text
http://localhost:5001/api/v1
```

Los endpoints permiten realizar operaciones de consulta, creacion, modificacion y eliminacion de los recursos del sistema.

Las respuestas de la API se intercambian en formato JSON.

# Manejo de errores

El proyecto contempla el manejo de errores HTTP para ofrecer respuestas adecuadas ante diferentes situaciones.

- **200:** solicitud procesada correctamente.
- **201:** recurso creado correctamente.
- **400:** solicitud incorrecta o datos invalidos.
- **404:** recurso o ruta no encontrada.
- **500:** error interno del servidor.

El Backend devuelve respuestas JSON, mientras que el Frontend dispone de paginas personalizadas para los errores 404 y 500.

#  Base de datos

El sistema utiliza MySQL 8.0 como motor de base de datos relacional.

La informacion se organiza mediante tablas relacionadas que permiten administrar las entidades del centro medico y mantener la integridad de los datos.

El acceso a la base de datos se realiza desde la capa Repository, mediante consultas SQL parametrizadas.

La inicializacion de la estructura de la base de datos se encuentra definida en:

```text
db/init.sql
```

#  Control de versiones y trabajo colaborativo

El desarrollo utiliza Git y GitHub para el control de versiones y la integracion de cambios.

Se trabaja con ramas para organizar las funcionalidades:

- `main`: rama principal del proyecto.
- `develop`: rama de integracion de funcionalidades.
- `feature/*`: ramas destinadas al desarrollo de nuevas funcionalidades.

Los cambios se integran mediante Pull Requests, permitiendo revisar las modificaciones antes de incorporarlas a `develop`.

#  Objetivo academico

Este proyecto fue desarrollado como parte de un Proyecto Integrador, con el objetivo de aplicar los conocimientos adquiridos durante la formacion en desarrollo de software.

Se ponen en practica conceptos de:

- Programacion en Python.
- Desarrollo de aplicaciones web con Flask.
- Diseño y consumo de API REST.
- Arquitectura de software por capas.
- Bases de datos relacionales y consultas SQL.
- Validacion de datos.
- Manejo de excepciones y errores HTTP.
- Control de versiones con Git y GitHub.
- Contenedorizacion y despliegue con Docker.

  
---

**Repositorio:** [Sistema de Turnos Medicos](https://github.com/Denis-vm/Sistema_de_turnos_medicos)

**Proyecto Integrador – Desarrollo de Software**