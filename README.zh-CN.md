# EasyTier Homebrew tap

[English](README.md) | 简体中文

使用 [EasyTier 官方发布包](https://github.com/EasyTier/EasyTier/releases)安装 `easytier-core` 和 `easytier-cli`，支持 Apple Silicon、Intel Mac 和 `brew services`。

## 安装

```sh
brew tap mywnep/easytier
brew trust --formula mywnep/easytier/easytier
brew install mywnep/easytier/easytier
```

## 使用

`easytier-core` 负责组网，`easytier-cli` 管理正在运行的实例。启动 Homebrew 服务前，先在 EasyTier GUI 中停止网络，避免多个实例冲突。

安装时会创建 `$(brew --prefix)/etc/easytier` 目录。可以在该目录下用示例创建 `config.toml`，也可以使用 EasyTier GUI 导出的配置。

```sh
cp -n "$(brew --prefix)/share/easytier/config.toml.example" "$(brew --prefix)/etc/easytier/config.toml"
chmod 600 "$(brew --prefix)/etc/easytier/config.toml"
```

编辑 `$(brew --prefix)/etc/easytier/config.toml`，设置自己的网络名称、密钥和对端节点。保留 `rpc_portal = "127.0.0.1:15888"` 以便在本机管理。配置方法见 [EasyTier 文档](https://easytier.cn/guide/network/configurations.html)。

检查配置后，启动服务并设为开机运行。创建虚拟网卡需要 root 权限：

```sh
easytier-core --config-file "$(brew --prefix)/etc/easytier/config.toml" --check-config
sudo brew services start mywnep/easytier/easytier
easytier-cli peer
```

修改配置后运行 `sudo brew services restart mywnep/easytier/easytier`。此安装使用 `brew services` 管理服务，不要同时使用 `easytier-cli service`。

服务的标准输出和错误日志都写入 `$(brew --prefix)/var/log/easytier.log`。如果日志目录不存在，Homebrew 会在启动服务时创建它。

## 升级

服务不再创建或使用 `$(brew --prefix)/var/lib/easytier` 作为工作目录。这样用 `sudo` 启动服务时，就不会为此创建归 root 所有的 `$(brew --prefix)/var/lib`。

如果用过旧工作目录，请检查其中是否有需要保留的文件，并将配置中依赖该目录的相对路径改为绝对路径。升级不会迁移这些文件，也不会更改旧目录的所有者。

如果服务正在运行，请先停止服务，升级后再启动。

```sh
sudo brew services stop mywnep/easytier/easytier
brew update
brew upgrade mywnep/easytier/easytier
sudo brew services start mywnep/easytier/easytier
```

## 卸载

```sh
sudo brew services stop mywnep/easytier/easytier
brew uninstall mywnep/easytier/easytier
```

卸载后，`$(brew --prefix)/etc/easytier` 中的配置文件和服务日志都会保留。

## 参考资源

- [EasyTier](https://github.com/EasyTier/EasyTier)：上游项目与安装说明。
- [EasyTier 文档](https://easytier.cn/)：组网与配置指南。
- [Brewforge easytier-gui](https://github.com/Brewforge/homebrew-chinese/blob/main/Casks/e/easytier-gui.rb)：图形客户端的 Homebrew Cask，参见上游 [Homebrew 安装方式讨论（#185）](https://github.com/EasyTier/EasyTier/issues/185)。
