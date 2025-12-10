# 依赖包处理说明

## 问题
原项目使用了 4 个本地 JAR 包（在 `libs/` 目录中），但作者没有提供这些文件。

## 已完成的修复

✅ **已将所有本地依赖替换为 Maven 标准依赖**

### 替换清单

| 缺失的本地文件 | 替换为 Maven 依赖 |
|------------|---------------|
| `libs/sootclasses-trunk-jar-with-dependencies.jar` | `ca.mcgill.sable:soot:3.3.0` |
| `libs/soot-infoflow-classes.jar` | `de.fraunhofer.iem:soot-infoflow:2.7.1` |
| `libs/soot-infoflow-android-classes.jar` | `de.fraunhofer.iem:soot-infoflow-android:2.7.1` |
| `libs/apktool_2.4.0.jar` | `brut.androlib:androlib:2.4.0` |

## 下一步操作

### 在 IntelliJ IDEA 中：

1. 右键点击 `pom.xml`
2. 选择 **Maven → Reload Project**
3. 等待依赖下载完成

### 在 Eclipse 中：

1. 右键点击项目
2. 选择 **Maven → Update Project**
3. 勾选 "Force Update of Snapshots/Releases"
4. 点击 OK

### 使用命令行（需要安装 Maven）：

```bash
mvn clean install
```

## 注意事项

- 所有依赖将从 Maven 仓库自动下载，无需手动操作
- 已添加 Soot 官方仓库以确保依赖可用
- 版本已选择兼容版本，确保项目可以正常编译

## 如果仍然遇到问题

请查看详细文档：`依赖问题解决方案.md`

---
*修改日期：2025-12-10*

