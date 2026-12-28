# Verified Disk Copy

[English](../README.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · **简体中文** · [日本語](README.ja.md)

![像素动画：复制文件并逐一检查，损坏的文件会重新复制](demo.gif)

您复制了一个装满照片和回忆的硬盘。所有文件都完好吗？这个小程序可以复制文件夹或整个硬盘，然后重新读取副本并检查每个文件。

## 使用方法

1. 安装 [Python](https://www.python.org/downloads/) 3.8 或更高版本，并下载 `verified_copy.py`。
2. 运行以下命令并回答英文问题。选择 1 进行复制，输入 `yes` 开始：

   ```
   python verified_copy.py
   ```

3. 完成后，安全弹出目标硬盘并重新连接。这样检查时读取的是硬盘，而不是电脑内存。
4. 再次运行，选择 2 进行验证。

### 使用命令

```
python verified_copy.py copy SOURCE DESTINATION
python verified_copy.py verify DESTINATION
```

## 结果说明

- `VERIFIED`：所有已复制的文件都完好。
- `NOT VERIFIED`：有文件缺失、损坏或无法读取。报告会列出这些文件。
- `STOPPED`：无法继续。提示信息会说明原因。

## 它的保证

- 只读取原始文件，绝不修改或删除。
- 绝不覆盖或删除目标位置的文件。损坏的副本会移到 `_verified-copy/set-aside`。
- 可以中途停止，也不怕停电：再次运行同一命令即可继续。
- 记录和报告保存在副本内的 `_verified-copy` 中，其中包含您的文件名。
- 不使用互联网。

## 信任之前请注意

- **不要因为有了一个副本就删除原始文件。** 请至少保留两个副本，并放在不同地点。
- 如果硬盘有异响、断开连接或出现读取错误，请不要使用本程序。继续读取可能使情况恶化，请寻求专业帮助。
- 它不会同步两个文件夹。如果原始文件之后有变化，它会提醒您，但不会改动旧副本。
- 保留内容、名称和修改日期。不保留权限、创建日期和链接；跳过的链接会列在报告中。
- 数十万个小文件可能需要很多小时。
- 已在 Windows 11 和 Linux 上通过 18 项故意破坏副本的测试。未在 macOS 上测试。

## 运行测试

```
python -m unittest -v
```

## 致谢

代码和文档由 Anthropic 的 AI 模型 Claude 编写。

## 许可证

[MIT](../LICENSE)
