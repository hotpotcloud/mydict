# 本地英汉词典 - 开发任务

## 项目目标
构建一个PC端本地英汉词典，使用SQLite数据库，前端使用Tauri。

## 技术栈
- 前端: Tauri (Rust + Webview)
- UI: Vue3 + TailwindCSS
- 数据库: SQLite (better-sqlite3)
- 打包: 单文件可执行程序

## 数据库设计

### 表结构
1. `words` - 核心词库
2. `categories` - 分类标签
3. `word_categories` - 词-分类关联
4. `history` - 查询历史
5. `favorites` - 收藏夹
6. `settings` - 用户配置

### words 表字段
- id INTEGER PRIMARY KEY
- word TEXT NOT NULL (英文单词)
- phonetic_us TEXT (美式音标)
- phonetic_uk TEXT (英式音标)
- definition TEXT NOT NULL (中文释义)
- examples TEXT (例句，JSON格式)
- collocations TEXT (常见搭配)
- etymology TEXT (词源)
- difficulty INTEGER DEFAULT 3 (难度等级1-5)
- frequency INTEGER DEFAULT 0 (查询频率)
- created_at TIMESTAMP
- updated_at TIMESTAMP

### categories 表字段
- id INTEGER PRIMARY KEY
- name TEXT NOT NULL (分类名: CET4/CET6/雅思/托福/自定义)
- color TEXT (UI配色标识)
- is_builtin BOOLEAN DEFAULT 0 (是否系统内置)

### history 表字段
- id INTEGER PRIMARY KEY
- word_id INTEGER FOREIGN KEY
- query_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
- is_fuzzy BOOLEAN DEFAULT 0 (是否模糊匹配)

## 界面设计

### 1. 主界面 - 查询模式
- 顶部搜索栏，支持实时模糊匹配
- 最近查询历史展示
- 查询结果卡片展示：
  - 单词 + 音标(英美)
  - 标签(CET6/雅思等)
  - 中文释义
  - 例句列表
  - 常见搭配
  - 难度等级和查询次数
- 收藏按钮
- 导航按钮(上一个/下一个)

### 2. 模糊匹配/候选列表
- 输入时实时显示相关结果
- 支持键盘上下导航

### 3. 生词本/收藏管理
- 分类筛选标签
- 排序选项(频率/时间/字母/难度)
- 单词列表表格
- 批量操作(导出/删除)
- 学习统计

### 4. 词条编辑界面
- 单词、音标编辑
- 中文释义编辑
- 例句编辑(中英文对照)
- 分类标签选择
- 难度等级选择

## 核心交互流程

### 查询流程
- 用户输入 → 实时模糊匹配
- 精确匹配 → 显示详情
- 候选列表 → 用户选择 → 显示详情

### 快捷键
- Ctrl+F: 聚焦搜索框
- Esc: 清空/返回
- Ctrl+D: 收藏当前词
- ↑↓: 候选列表导航

### 数据导入流程
- 设置 → 数据管理
- 导入CSV/JSON
- 导出备份
- 合并词库

## 关键功能规格
- 搜索: 前缀匹配、模糊搜索(编辑距离≤2)、中文反向查询
- 发音: 本地TTS或在线API缓存
- 离线: 完全本地运行
- 备份: 自动导出JSON
- 快捷键: 全局热词唤醒(Ctrl+Alt+Space)

## 开发步骤
1. 初始化Tauri项目
2. 配置SQLite数据库和表结构
3. 实现核心查询API
4. 构建查询界面
5. 实现收藏/历史功能
6. 构建生词本管理界面
7. 实现词条编辑功能
8. 添加数据导入导出
9. 打包发布
