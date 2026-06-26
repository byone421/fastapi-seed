# fastapi-seed

一个基于 FastAPI、SQLAlchemy 2.0、MySQL 和 Redis 的后端种子项目，适合用来快速启动新的 API 服务。

这个项目偏向“可直接扩展”的基础骨架，已经内置用户注册登录、用户表 CRUD、统一返回结构、环境切换、日志、CORS、分页参数和 Bearer Token 校验。

## 环境要求

本项目当前开发环境：

- Python 3.12.8
- MySQL 8.0
- Redis 5.0.14.1

主要 Python 依赖见 [requirements.txt](requirements.txt)：

- FastAPI
- Pydantic v2
- SQLAlchemy 2.0
- asyncmy
- redis
- uvicorn
- pydantic-settings

Redis 5.x 不支持 Redis 6 引入的 `HELLO` 命令，所以项目默认配置：

```env
REDIS_PROTOCOL=2
```

这样 `redis-py` 会使用 RESP2 协议连接 Redis，兼容 Redis 5.0.14.1。

## 功能特性

- 按业务模块组织代码
- `auth` 模块：注册、登录、UUID token 生成
- `user` 模块：用户 CRUD
- Redis 存储登录 token
- `users` 接口统一 Bearer Token 校验
- 可复用分页参数 `page / page_size`
- 统一接口返回 `Result(code, msg, data)`
- 统一处理 Pydantic 参数校验错误
- 支持 `dev / test / prod` 三套环境
- 支持 CORS
- 控制台和文件日志

## 目录结构

```text
fastapi-seed/
|-- src/
|   |-- auth/
|   |   |-- router.py          # auth 路由
|   |   |-- schemas.py         # auth 请求和响应模型
|   |   |-- service.py         # auth 业务逻辑
|   |   |-- dependencies.py    # auth 依赖，例如当前用户校验
|   |   |-- store.py           # token 存储，当前使用 Redis
|   |   |-- utils.py
|   |   |-- constants.py
|   |   |-- config.py
|   |   `-- exceptions.py
|   |-- user/
|   |   |-- router.py          # user 路由
|   |   |-- schemas.py         # user 请求和响应模型
|   |   |-- models.py          # user SQLAlchemy 模型
|   |   |-- service.py         # user 业务逻辑
|   |   |-- dependencies.py    # user 依赖
|   |   |-- utils.py
|   |   |-- constants.py
|   |   |-- config.py
|   |   `-- exceptions.py
|   |-- config.py             # 全局配置
|   |-- database.py           # MySQL 异步连接
|   |-- redis_client.py       # Redis 客户端
|   |-- logging_config.py     # 日志配置
|   |-- pagination.py         # 通用分页参数
|   |-- response.py           # 统一返回 Result
|   |-- exceptions.py         # 全局异常
|   |-- models.py             # SQLAlchemy Base
|   `-- main.py               # FastAPI 应用入口
|-- tests/
|-- .env
|-- .env.test
|-- .env.prod
|-- requirements.txt
`-- README.md
```

## 环境配置

项目支持三套环境：

- `dev`
- `test`
- `prod`

默认加载规则：

- `dev` 加载 `.env`
- `test` 加载 `.env.test`
- `prod` 加载 `.env.prod`

当前三套配置暂时都指向同一个 MySQL 和 Redis，后续可以按需替换：

```env
DATABASE_URL_DEV=mysql+asyncmy://root:root@127.0.0.1:3306/demo?charset=utf8mb4
DATABASE_URL_TEST=mysql+asyncmy://root:root@127.0.0.1:3306/demo?charset=utf8mb4
DATABASE_URL_PROD=mysql+asyncmy://root:root@127.0.0.1:3306/demo?charset=utf8mb4

REDIS_URL_DEV=redis://127.0.0.1:6379/0
REDIS_URL_TEST=redis://127.0.0.1:6379/0
REDIS_URL_PROD=redis://127.0.0.1:6379/0
REDIS_PROTOCOL=2
TOKEN_EXPIRE_SECONDS=86400
```

## 启动项目

安装依赖：

```powershell
pip install -r requirements.txt
```

开发环境启动：

```powershell
python -m src.main --env dev --reload
```

测试环境启动：

```powershell
python -m src.main --env test
```

正式环境启动：

```powershell
python -m src.main --env prod
```

默认服务地址：

```text
http://127.0.0.1:8000
```

接口文档：

- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/redoc`

## 数据库表

当前示例使用 `user` 表：

```sql
create table user
(
    id          int auto_increment comment '主键'
        primary key,
    username    varchar(20)  not null comment '姓名',
    password    varchar(32)  null comment '密码',
    age         int          not null comment '年龄',
    user_no     varchar(255) not null comment '用户编号',
    nick_name   varchar(255) not null comment '昵称',
    grade       int          null comment '等级',
    create_time datetime     null,
    other_time  date         null
)
    charset = utf8mb4;
```

## 接口返回格式

所有接口统一返回：

```json
{
  "code": 200,
  "msg": "success",
  "data": {}
}
```

参数校验错误也会返回统一结构：

```json
{
  "code": 422,
  "msg": "Validation error",
  "data": []
}
```

## 登录和 Token

登录使用：

```text
username + password
```

登录成功后生成 UUID token，并存入 Redis：

```text
key:   auth:token:{token}
value: user_id
ttl:   TOKEN_EXPIRE_SECONDS
```

访问 `users` 模块接口时，需要带 Bearer Token：

```http
Authorization: Bearer <access_token>
```

## 分页

列表接口使用统一分页参数：

```text
page=1
page_size=20
```

分页参数定义在 `src/pagination.py`，后续其他模块可以直接复用。

## 日志

项目内置基础日志能力：

- 控制台输出
- 文件输出
- 请求访问日志

默认日志文件：

```text
logs/app.log
```

当前日志滚动策略是按大小切分：

- 单个文件最大 10MB
- 保留 5 个备份

## 说明

- 当前 token 使用 UUID，适合作为种子项目示例
- 当前密码未做哈希处理，正式项目应改成哈希存储
- Redis 5.x 环境建议保持 `REDIS_PROTOCOL=2`
- 如果部署到 Redis 6+，也可以继续使用 RESP2；需要 RESP3 时再改为 `REDIS_PROTOCOL=3`

