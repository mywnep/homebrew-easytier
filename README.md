# EasyTier Homebrew tap

English | [简体中文](README.zh-CN.md)

Install `easytier-core` and `easytier-cli` from [official EasyTier releases](https://github.com/EasyTier/EasyTier/releases), with support for Apple Silicon, Intel Macs, and `brew services`.

## Installation

```sh
brew tap mywnep/easytier
brew trust --formula mywnep/easytier/easytier
brew install mywnep/easytier/easytier
```

## Usage

`easytier-core` runs the network; `easytier-cli` manages a running instance. Stop the network in EasyTier GUI before starting the Homebrew service to avoid conflicting instances.

Create your configuration from the installed example, or use a configuration exported from EasyTier GUI:

```sh
cp -n "$(brew --prefix)/share/easytier/config.toml.example" "$(brew --prefix)/etc/easytier/config.toml"
chmod 600 "$(brew --prefix)/etc/easytier/config.toml"
```

Edit `$(brew --prefix)/etc/easytier/config.toml` to set your network name, secret, and peers. Keep `rpc_portal = "127.0.0.1:15888"` for local management. See the [EasyTier documentation](https://easytier.cn/guide/network/configurations.html) for configuration details.

Check the configuration, then start the service at boot. Root privileges are needed to create the virtual network interface:

```sh
easytier-core --config-file "$(brew --prefix)/etc/easytier/config.toml" --check-config
sudo brew services start mywnep/easytier/easytier
easytier-cli peer
```

After changing the configuration, run `sudo brew services restart mywnep/easytier/easytier`. Logs are written to `$(brew --prefix)/var/log/easytier.log`. Use `brew services` to manage this installation instead of `easytier-cli service`.

To upgrade a running service:

```sh
sudo brew services stop mywnep/easytier/easytier
brew update
brew upgrade mywnep/easytier/easytier
sudo brew services start mywnep/easytier/easytier
```

## Uninstallation

```sh
sudo brew services stop mywnep/easytier/easytier
brew uninstall mywnep/easytier/easytier
```

Configuration in `$(brew --prefix)/etc/easytier`, state in `$(brew --prefix)/var/lib/easytier`, and logs are preserved.

## References

- [EasyTier](https://github.com/EasyTier/EasyTier): upstream project and installation instructions.
- [EasyTier documentation](https://easytier.cn/en/): networking and configuration guides.
- [Brewforge easytier-gui](https://github.com/Brewforge/homebrew-chinese/blob/main/Casks/e/easytier-gui.rb): Homebrew cask for the graphical client. See the upstream [Homebrew installation discussion (#185)](https://github.com/EasyTier/EasyTier/issues/185).
