# Taller Mecanico

Proyecto de Django para la gestion de un taller mecanico.

Tema asignado: Taller mecanico
Autor: Jose Paucar David R.
Repositorio: https://github.com/tu-usuario/taller-app

## Tablas

El proyecto tiene 4 tablas:

- Categoria: el tipo de servicio (frenos, motor, mantenimiento, etc.)
- Repuesto: las piezas que se usan en los servicios
- Servicio: pertenece a una categoria y puede usar varios repuestos
- OrdenTrabajo: un vehiculo que entra al taller por un servicio. Guarda quien la creo

Relaciones:

- Servicio -> Categoria (ForeignKey)
- OrdenTrabajo -> Servicio (ForeignKey)
- OrdenTrabajo -> User, campo creado_por (ForeignKey)
- Servicio <-> Repuesto (ManyToMany)

## Como levantar el proyecto

1. Clonar el repositorio y entrar a la carpeta:
  git clone https://github.com/tu-usuario/taller-app
  cd taller-app

2. Crear y activar el entorno virtual:
  python3 -m venv venv
  source venv/bin/activate

3. Instalar las dependencias:
  pip install -r requirements.txt

4. Crear la base de datos (esto tambien crea los grupos):
  python manage.py migrate

5. Cargar los datos de prueba:
  python manage.py cargar_datos

6. Levantar el servidor:
  python manage.py runserver

Abrir en el navegador: http://127.0.0.1:8000/

## Datos de prueba

El comando `python manage.py cargar_datos` crea los usuarios de abajo y
al menos 5 registros en cada tabla. Se puede ejecutar varias veces sin duplicar datos.

## Usuarios de prueba

| Usuario | Contrasena | Grupo |
|---|---|---|
| superadmin | Super12345* | superusuario |
| administrador1 | Admin12345* | administradores |
| consultor1 | Consul12345* | consultores |
| consultor2 | Consul12345* | consultores |

## Permisos de los grupos

- administradores: crean, editan y borran en las 4 tablas.
- consultores: pueden ver todo y crear ordenes de trabajo. Solo pueden editar o borrar las ordenes que ellos mismos crearon.

Quien se registra desde la pagina entra al grupo consultores.