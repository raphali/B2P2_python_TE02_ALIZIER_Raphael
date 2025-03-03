# Base de dev pour WordPress avec Docker

## Services

- wordpress-db: MySQL
    - Port: 3306
    - Volume: ./db
- wordpress: WordPress
    - Port: 80
    - Volume: ./html
- wordpress-pma: phpMyAdmin
    - Port: 8001