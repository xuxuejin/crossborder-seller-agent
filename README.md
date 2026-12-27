# Cross-border Seller Agent

基于 FastAPI 的跨境电商 Agent 后端学习项目。项目使用 FastAPI、Pydantic Settings、SQLAlchemy 2 异步 ORM、MySQL 和 Alembic。数据库 schema 通过迁移管理，不在应用启动时自动建表。

## 技术栈

- Python 3.13+
- FastAPI、Pydantic Settings
- SQLAlchemy 2 Async ORM、MySQL（`aiomysql`）
- Alembic 数据库迁移
- uv 依赖管理

## 目录结构

```text
app/
├── api/
│   ├── health.py          # 服务级存活/就绪检查
│   └── v1/                # v1 路由与 endpoint
├── config/settings.py     # 环境变量和应用设置
├── db/
│   ├── base.py            # ORM 声明基类和公共字段
│   └── session.py         # 异步 engine、Session 工厂和请求依赖
├── models/                # SQLAlchemy ORM 模型
├── schemas/               # Pydantic 请求/响应模型
├── services/              # 业务逻辑
└── main.py                # 应用工厂和 FastAPI 实例
migrations/
├── env.py                 # Alembic 运行环境、metadata 和数据库连接
├── script.py.mako         # revision 文件模板
└── versions/              # 已生成的 schema 迁移历史
alembic.ini                # Alembic 主配置
tests/                     # 自动化测试
```

## 新同事首次运行

### 1. 安装依赖

```bash
uv sync --locked
```

`uv.lock` 锁定了依赖版本。团队成员应使用锁文件同步环境，不要各自随意升级依赖。

### 2. 配置本地环境

从示例文件创建本地 `.env`：

```bash
cp .env.example .env
```

在 `.env` 中设置可访问的 MySQL 数据库 URL：

```dotenv
DATABASE_URL=mysql+aiomysql://<user>:<password>@<host>:3306/seller_agent
```

`DATABASE_URL` 是必填设置。MySQL 中的 `seller_agent` database/schema 应预先存在；Alembic 负责在它里面创建和变更表，不负责创建 MySQL database/schema。`.env` 已加入 `.gitignore`，不要提交真实密码。`.env.example` 只保存不含真实凭据的样例。

如果密码包含 URL 特殊字符，需要按 URL 编码规则转义。

### 3. 创建/升级本地数据库结构

```bash
uv run alembic upgrade head
```

当前没有任何 revision 时，upgrade 不会创建业务表。添加第一个 ORM 模型和对应迁移后，再执行此命令应用迁移。

### 4. 启动开发服务器

```bash
uv run fastapi dev
```

FastAPI CLI 从 `pyproject.toml` 的 `app.main:app` entrypoint 启动开发服务，并启用热重载。API 文档默认在 `/docs`，ReDoc 在 `/redoc`。

## 配置说明

`app/config/settings.py` 中的 `Settings` 从进程环境变量和 `.env` 读取配置。进程环境变量优先于 `.env`。`database_url: str` 是必填项；Pylance 对 `Settings()` 可能提示缺少构造参数，这是因为静态检查器看不到 Pydantic Settings 的环境变量来源，运行时仍由 Settings 加载和校验配置。

部署环境应通过平台的环境变量或 secret 注入配置，不要依赖部署包中的 `.env` 文件。至少需要设置 `DATABASE_URL`；其他配置以 `Settings` 字段为准。

## Alembic 迁移工作流

### Alembic 文件职责

- `alembic.ini`：迁移目录、Python import 路径和 Alembic 日志等配置。真实数据库 URL 由 `migrations/env.py` 从 Settings 读取，不要把生产密码写在此文件。
- `migrations/env.py`：Alembic 每次运行命令时执行。这里导入 `Base.metadata` 和模型模块，创建异步连接，并定义在线/离线迁移行为。
- `migrations/script.py.mako`：生成 revision 文件时使用的模板，通常无需修改。
- `migrations/versions/`：每次 schema 变更对应一份 Python revision。它们是数据库结构的版本历史，必须提交到 Git。
- 数据库中的 `alembic_version` 表：Alembic 自动维护的当前 revision 记录，不是仓库里的文件。

迁移命令从项目根目录执行，并确保 `DATABASE_URL` 指向目标数据库。

### 添加第一个表

1. 在 `app/models/` 下定义 SQLAlchemy 模型，并继承 `app.db.base.Base`。
2. 让 `migrations/env.py` 能导入这个模型。当前 `app/models/__init__.py` 是空文件；仅写 `import app.models` 不会自动发现目录下所有模块。新增模型后，应在 `app/models/__init__.py` 显式导入模型（或在 `env.py` 显式导入模型模块），确保模型表注册到 `Base.metadata`。
3. 生成候选迁移：

   ```bash
   uv run alembic revision --autogenerate -m "create product table"
   ```

4. 检查 `migrations/versions/` 新生成的脚本，确认表名、字段类型、nullable、默认值、索引、外键以及 downgrade 操作符合预期。Autogenerate 只是候选脚本，不应未经检查直接应用。
5. 应用迁移：

   ```bash
   uv run alembic upgrade head
   ```

Alembic 对比当前数据库 schema 和已加载的 `Base.metadata`。如果模型没有导入到 metadata，自动生成会看不到该模型。

### 常用命令

查看数据库当前 revision：

```bash
uv run alembic current
```

查看迁移历史和分支头：

```bash
uv run alembic history
uv run alembic heads
```

将数据库升级到所有已提交迁移的最新版本：

```bash
uv run alembic upgrade head
```

升级到指定 revision：

```bash
uv run alembic upgrade <revision_id>
```

回退一条迁移：

```bash
uv run alembic downgrade -1
```

回退可能删除表或数据。先阅读该迁移的 `downgrade()`，并确保目标环境已有备份；生产环境不要把 downgrade 当作无风险的常规操作。

生成离线 SQL 供审查或由受控流程执行（可选）：

```bash
uv run alembic upgrade head --sql
```

普通开发和部署通常直接使用 `alembic upgrade head`，不需要先手工生成 SQL 文件。

### 日常 schema 修改

每次模型 schema 变更都创建一条新的 revision：

```bash
uv run alembic revision --autogenerate -m "describe schema change"
```

审查脚本后，将迁移文件与模型代码一起提交。团队成员拉取更新后运行：

```bash
uv sync --locked
uv run alembic upgrade head
```

不要修改已经应用到共享环境或生产环境的旧 revision；追加新的 revision 表达后续变更。迁移是团队共享的 schema 历史。

## 测试环境

测试必须使用独立的测试数据库，不能将 `.env` 或 `DATABASE_URL` 指向生产库。为测试环境设置独立的 `DATABASE_URL`，先在测试数据库应用迁移：

```bash
DATABASE_URL='mysql+aiomysql://<user>:<password>@<test-host>:3306/seller_agent_test' \
  uv run alembic upgrade head
```

再运行项目测试：

```bash
uv run python -m unittest discover -v
```

测试代码应通过 `create_app(test_settings)` 或依赖覆盖使用测试配置；测试数据清理和事务隔离由测试设计负责。不要让测试命令对开发库或生产库运行迁移/清理操作。

## 上线前与部署

部署流水线或发布操作应针对目标环境的备份数据库凭据执行，通常按以下顺序：

1. 构建发布版本并安装锁定依赖：

   ```bash
   uv sync --locked --no-dev
   ```

2. 在部署环境注入该环境的 `DATABASE_URL` 和其他必需配置，不将密钥写入仓库或镜像。
3. 运行自动化测试和迁移审查；确认迁移已提交，且已评估锁表时间、数据回填和向后兼容性。
4. 备份数据库，并在目标环境执行迁移：

   ```bash
   uv run alembic upgrade head
   uv run alembic current
   ```

5. 启动应用：

   ```bash
   uv run fastapi run
   ```

生产发布应由一个受控迁移步骤执行一次 upgrade，再滚动发布应用实例，避免多个应用 worker 同时竞争执行迁移。破坏性 schema 变更通常分阶段发布：先做兼容性扩展和数据回填，应用切换完成后，再通过后续迁移删除旧结构。

## 健康检查端点

- `GET /health/live`：进程存活检查，不应因数据库短暂故障而失败。
- `GET /health/ready`：就绪检查；接入后应执行轻量数据库探测，数据库不可用时返回 HTTP 503。
- `/docs`：Swagger UI。
- `/redoc`：ReDoc。

## 开发约定

- 路由按功能模块放在 `app/api/`；v1 模块路由由 `app/api/v1/router.py` 汇总，应用入口只注册顶层 router。
- 请求和响应结构放在 `app/schemas/`，ORM 表放在 `app/models/`，业务逻辑放在 `app/services/`。
- 使用 `app/db/session.py` 的请求依赖获取 `AsyncSession`；engine 是应用级资源，不能在每个请求中重新创建。
- 不在应用启动时调用 `Base.metadata.create_all()`；所有数据库结构变更走 Alembic。
