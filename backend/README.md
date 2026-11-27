### Instrucciones de ejecución de la API.

## Requisitos
    - Python 3.14
    - PostgreSQL.
    - pip y soporte para entorno virtual de Python

## Setup
Navegar al directorio con la applicación. En este paso parte-3.

1. Crear un entorno virtual

```bash
python3 -m venv .venv
```

Activarlo. Según el sistema operativo puede variar. Asumimos el uso de Linux.

```bash
source .venv/bin/activate
```

2. Instalar las dependencias
Instala las librerías necesarias para la ejecución.

```bash
python3 -m pip install -r requirements.txt
```

## Configurar PostgreSQL

La API necesita de una base de datos de PostgreSQL. Antes de emepzar con la ejecución hay que asegurarse que el servidor de PostgreSQL está activo y que existe al menos una base de datos con un usuario con **permiso para crear tablas**.

Sabiendo esto, necesitaremos la URI de conexión a dicha base de datos con el usuario. La URI deberá seguir el formato estándar:

```
postgresql://username:password@host:port/database_name
```

Por ejemplo, si asumimos que tenemos un usuario llamado **alumno** con contraseña **alumno** y acceso y permisos de creación de tablas para una base de datos llamada **games_db** que se ejecuta de forma local en el puerto por defecto. Entonces la URI de conexión se vería:

```
postgresql://alumno:alumno@127.0.0.1:5432/database_name
```

## Ejecutar la aplicación

Hemos desarrollado un parseador de argumentos por terminal que modifica el funcionamiento de la aplicación. 

| Argument | Requerido | Por Defecto | Descripcion |
|:-:|:-:|:-:|:-|
| `-u, --uri` | Si | None | URI de conexión a la base de datos de PostgreSQL |
| `-r, --reset/--no-reset` | No | True | Indica si se debe reiniciar el esquema de la base de datos y cargar los datos iniciales. Se puede desactivar mediante --no-reset. |
| `-p, --path` | No | ./data.json | Ruta al archivo JSON que contengan los datos iniciales de juegos. |
| `-h` | - | - | Argumento especial, si está presente se muestra un pequeño menu de ayuda con mas información acerca de la ejecución de la API. Ponerlo implica que la app no se ejecutará. |

**NOTA**: Si el usuario o la contraseña de la URI de PostgreSQL tiene caractéres especiales, como $, puede ser necesario rodear la URI con ''.


**Ejemplos**

- Reiniciar la base de datos (comportamiento predeterminado):

```bash
python3 app.py --uri 'postgresql://usuario:contraseña@localhost:5432/juegos'
```

- Sin reiniciar la base de datos:

```bash
python3 app.py --uri 'postgresql://usuario:contraseña@localhost:5432/juegos' --no-reset
```

- Reiniciar la base de datos indicando un archivo de datos diferente:

```bash
python3 app.py --uri 'postgresql://usuario:contraseña@localhost:5432/juegos' --path 'ruta/archivo.json'
```

- Mostrar el menú de ayuda

```bash
python3 app.py -h
```

Recomendamos que la primera vez que se ejecute la práctica se ejecute de la forma predeterminada, y asegurandose que se cargan los datos por defecto, sino se iniciará la API sin datos.

```bash
python3 app.py --uri 'postgresql://usuario:contraseña@localhost:5432/juegos'
```

## Comprobar que funciona la API

Algunos de los test implementados para comprobar que la API funciona como se espera asumen que se ejecuta con, al menos, los datos por defecto. Para comprobar que la API funciona como se espera realizar los siguientes paso

1. Activar el entorno virtual
```bash
source .venv/bin/activate
```

2. Iniciar la API en una terminal:

```bash
python3 app.py --uri 'postgresql://usuario:contraseña@localhost:5432/juegos'
```

3. Ejecutar los tests de otra terminal, que ha de tener el entorno virtual tambien activado

```bash
python3 test.py
```

Se mostrará por pantalla en verde los tests que se han pasado y en rojo los que han fallado