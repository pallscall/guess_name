# r1 项目简介

r1 是一个基于 Python Flask 框架开发的轻量级 Web 应用程序，主要目标是演示一个名为“Friends and Family”的简单猜谜游戏，并作为 Raven AI 训练环境的测试用例。该项目旨在解决如何快速搭建一个包含前端交互与后端逻辑的基础 Web 服务的问题，让用户能够通过网页表单输入名字进行猜测互动。

## 技术栈

- **后端**: Python 3.12, Flask 3.0.3
- **前端**: Jinja2 模板引擎, Bootstrap 4
- **部署**: Docker, Shell 脚本 (build_docker.sh)
- **数据库**: SQLite (预定义 schema.sql)

项目全面支持容器化部署，内置 Dockerfile 及构建脚本，并预定义了 SQLite 数据库模式，为数据持久化和跨平台运行提供了完整支持。
