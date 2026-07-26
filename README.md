# Workspace service
Backend-приложение для работы в workspace

- регистрация и вход пользователей;
- JWT аутентификация и авторизация;
- CRUD документов
- изменение ролей пользователей и их разрешений

  
## Стек
- Python 3.12
- FastAPI
- SQLAlchemy
- PostgreSQL
- Poetry
- Docker  

# Схема базы данных

<img width="826" height="521" alt="изображение" src="https://github.com/user-attachments/assets/1632882a-3de4-437f-9f73-fd88cca00196" />

База данных представлена в трех таблицах: users, roles, documents
  
  - **users** - информация о пользователях: ID, имя, email, пароль (хэш), role_id, is_acitve

Каждый пользователь имеет ровно одну роль. 

  - **documents** - информация о документах: ID, название, содержание, user_id (ID автора/владельца)

  - **roles** - информация о ролях и их разрешениях

## Роли и права по умолчанию

**viewer**: чтение документов

**member**: создание, изменение, удаление своих документов

**manager**: управление всеми документами независимо от владельца

**admin**: полный доступ к документам + изменение ролей пользователей и изменение их разрешений 


# Разрешения

**create** - возможность создавать свои документы (по умолчанию есть у ролей: member, manager, admin)

**update** - обновление своих документов (member, manager, admin)

**delete** - удаление своих документов (member, manager, admin)

**update_all** - обновление любых документов, в том числе чужих (manager, admin)

**delete_all** - удаление любых документов, в том числе чужих (manager, admin) 

**manage_roles** - возможность изменять роли пользователей, а также права ролей (admin)

Последнее разрешение не подвергается изменению и принадлежит только администратору

# Проверка доступа

Каждый защищенный запрос выполняется по следующему алгоритму:

1. Пользователь проходит JWT-аутентификацию.

2. Из токена извлекается идентификатор пользователя (user_id).
   
3. Из базы данных загружаются пользователь и его роль.

4. Проверяется:
   
    - существует ли пользователь
      
    - активна ли его учетная запись (is_active);
      
    - обладает ли его роль необходимым разрешением.
      
При успешной проверке выполняется запрошенная операция.

##  Автоматическая загрузка данных

При первом запуске приложения база данных автоматически заполняется тестовыми данными.

### Роли

#### viewer

```
role: viewer

create: false
update: false
delete: false
update_all: false
delete_all: false
manage_roles: false
```

#### member

```
role: member

create: true
update: true
delete: true
update_all: false
delete_all: false
manage_roles: false
```

#### manager

```
role: manager

create: true
update: true
delete: true
update_all: true
delete_all: true
manage_roles: false
```

#### admin

```
role: admin

create: true
update: true
delete: true
update_all: true
delete_all: true
manage_roles: true
```
### Тестовые пользователи

#### Viewer

```
user_id: 1
name: viewer
email: viewer@email.com
password: viewer_password
role: viewer
```

#### Member

```
user_id: 2
name: member
email: member@email.com
password: member_password
role: member
```

#### Manager

```
user_id: 3
name: manager
email: manager@email.com
password: manager_password
role: manager
```

#### Administrator

```
user_id: 4
name: admin
email: admin@email.com
password: admin_password
role: admin
```

# Коды ответов при работе с правами

**401 Unauthorized**

- отсутствует JWT-токен;
  
- токен недействителен;
  
- токен просрочен;
  
- пользователь не найден;
  
- учетная запись деактивирована.
  
**403 Forbidden**

пользователь аутентифицирован, но его роль не содержит необходимого разрешения.


## Запуск

1. **Клонировать репозиторий**

Из Github: **git clone https://github.com/keiDgh/workspace_service.git**

Перейти в директорию: **cd workspace_service**

2. **Создать .env**
```   
DB_USER=postgres

DB_PASSWORD=postgres

DB_NAME=workspace_service

DB_HOST=db

DB_PORT=5432


SECRET_KEY=super_secret_key

JWT_EXPIRE=60

REFRESH_EXPIRE=3600

ALGORITHM=HS256

APP_NAME=workspace_service
```

3. **Открыть Docker Desktop**
Убедитесь, что Docker Engine запущен

4. **Запустить приложение**
**docker compose up --build**

Если образ уже собирался:  **docker compose up**
