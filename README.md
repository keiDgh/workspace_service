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

## Роли

**viewer** - гость. По умолчанию есть право только на чтение документов

**member** - участник. Может создавать, менять, удалять свои документы

**manager** - менеджер. Имеет право создавать, менять, удалять любые документы, в том числе чужие

**admin** - администратор. Вдобавок ко всему администратор может управлять ролями пользователей, менять для каждой роли правила


# Разрешения

**create** - возможность создавать свои документы (по умолчанию есть у ролей: member, manager, admin)

**update** - обновление своих документов (member, manager, admin)

**delete** - удаление своих документов (member, manager, admin)

**update_all** - обновление любых документов, в том числе чужих (manager, admin)

**delete_all** - удаление любых документов, в том числе чужих (manager, admin) 

**manage_roles** - возможность изменять роли пользователей, а также права ролей (admin)

Последнее разрешение не подвергается изменению и принадлежит только администратору


## Запуск

1. **Клонировать репозиторий**

Из Github: **git clone https://github.com/keiDgh/workspace_service.git**

Перейти в директорию: **cd booking_service**

2. **Создать .env**
```   
DB_USER=postgres

DB_PASSWORD=postgres

DB_NAME=bookingservice

DB_HOST=db

DB_PORT=5432


SECRET_KEY=super_secret_key

JWT_EXPIRE=60

REFRESH_EXPIRE=3600

ALGORITHM=HS256

APP_NAME=booking_service
```

3. **Открыть Docker Desktop**
Убедитесь, что Docker Engine запущен

4. **Запустить приложение**
**docker compose up --build**

Если образ уже собирался:  **docker compose up**
